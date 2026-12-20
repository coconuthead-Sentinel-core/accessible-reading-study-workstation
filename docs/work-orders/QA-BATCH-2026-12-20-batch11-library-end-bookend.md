# Work Order — Batch 11 (`Q51`): Complete 3-Window Symmetry — Add Matched `[⏹ End]` Beside `[— Minimize]` in Library

- **Timestamp:** Sunday, December 20, 2026 · 8:18 AM (America/Chicago)
- **Status:** **IMPLEMENTED & VERIFIED (Batch 11)** — `scripts/ci_test_gate.py` passed (`ran 1425 | failures 0 | errors 0 | skipped 0`) plus live High-DPI `PrintWindow` verification confirming matched `[⏹ End]` and `[— Minimize]` side-by-side in Library.
- **Co-Created & Signed By:**
  - **Owner / Product Lead:** Falcon One
  - **Lead Coding Assistant:** Antigravity — call sign **Falcon**
  - **Visual Blueprint Diagram:** **Nano Banana** (Google Imaging Assistant)
- **Branch:** `antigravity/qa-batch11-library-end-bookend-2026-12-20`
- **Owner Authorization:** Explicit owner request (2026-12-20): add `[⏹ End]` immediately to the left of `[— Minimize]` on the Library window top bar so Main Dashboard, Study Workspace, and Library all share complete visual and functional alignment.

---

## Visual Blueprint (Nano Banana Schematic)

![Sentinel Forge — Complete 3-Window Top Bar Alignment (Q51 · Batch 11)](library-end-bookend-2026-12-20.jpg)

---

## Why We Are Making These Changes Together (4-Sentence Rationale)

Main Dashboard and Study Workspace both anchor matched `[⏹ End]` and `[— Minimize]` controls side-by-side at the top-right corner, while the newly rebuilt Library top bar only carried `[— Minimize]`. Adding the exact same `[⏹ End]` button immediately to the left of `[— Minimize]` inside Library's `lib_ctrl` frame brings all three primary windows into 100% visual and muscle-memory alignment, letting the owner close a sitting cleanly from Library without switching windows. Registering `("_library_session_end_btn", 0)` inside `_refresh_session_end_button()` ensures Library's `[⏹ End]` stays live-synced with active sitting state (showing whenever a sitting is active and hiding cleanly when idle, identical to Main and Study) and safely clears on window close. This work order, pseudocode, and Nano Banana schematic are committed and reviewed ahead of code so every future engineer sees the exact three-window contract.

---

## Scope Statement (`scope-first`)

### In Scope (`Q51`)
1. **Pure kernel (`lyceum/session_front.py`):**
   - Add `SESSION_END_BUTTON_ATTRS: tuple[tuple[str, int], ...]` listing the three primary window end-button slots (`("_session_end_button", 3)`, `("_study_session_end_btn", 0)`, `("_library_session_end_btn", 0)`) as one shared contract.
2. **UI wiring (`sentinel_personal_development.py`):**
   - Initialize `self._library_session_end_btn = None` alongside `_library_win`.
   - In `open_library()`:
     - Clear `self._library_session_end_btn = None` in `_on_close()`.
     - Create `self._library_session_end_btn` inside `lib_ctrl` with the exact same geometry and palette as Study's `_study_session_end_btn` (`text=WINDOW_END_LABEL`, `command=self.open_session_end_wizard`, `width=WINDOW_CTRL_WIDTH`, `font=("Segoe UI", 9, "bold")`, `bg=ACCENT_SLATE`, `fg=_ink(ACCENT_SLATE)`, `padx=4`, `pady=5`, `relief=tk.FLAT`, `borderwidth=0`).
     - Call `self._refresh_session_end_button(self._load_handoff_state())` right after building `lib_top` so `[⏹ End]` renders immediately beside `[— Minimize]` when a sitting is active.
   - In `_refresh_session_end_button()`: iterate over `SESSION_END_BUTTON_ATTRS` so Main, Study, and Library stay in 100% lockstep on start, edit, and end.
3. **Tests & Visual Proof:**
   - Headless contract test in `tests/test_session_front.py`.
   - Real-Tk 3-window symmetry test in `tests/test_qa_batch9_library_bar_2026_12_20.py` asserting Library's `[⏹ End]` sits directly left of `[— Minimize]` on the same row, matches Study's & Main's exact pixel width and height when a sitting is active, opens `open_session_end_wizard`, and hides cleanly when the sitting ends.
   - Live High-DPI `PrintWindow` screenshot of `📚 Library` confirming crisp single-row layout with `[⏹ End]` + `[— Minimize]`.
   - Full `scripts/ci_test_gate.py` (`0` failures, `0` errors, `0` skips), permanent shop records, GitHub push, and OneDrive + Desktop station sync.

---

## Pseudocode (Written Before Code — `classroom-code` & `sentinel-fix-log`)

```text
# 1. Pure Kernel (lyceum/session_front.py)
SESSION_END_BUTTON_ATTRS = (
    ("_session_end_button",       3),   # Main Dashboard top bar
    ("_study_session_end_btn",    0),   # Study Workspace top bar
    ("_library_session_end_btn",  0),   # Library Window top bar (Q51)
)

# 2. UI Wiring (sentinel_personal_development.py)
in BookReader.__init__:
    self._library_session_end_btn = None

in open_library():
    on close:
        self._library_session_end_btn = None
        self._library_win = None
        win.destroy()

    in lib_ctrl (side=RIGHT):
        pack self._library_min_btn (WINDOW_MIN_LABEL, width=WINDOW_CTRL_WIDTH, padx=4, pady=5) at side=RIGHT
        create self._library_session_end_btn (WINDOW_END_LABEL, command=self.open_session_end_wizard,
                                              width=WINDOW_CTRL_WIDTH, padx=4, pady=5)
    after lib_top is built:
        self._refresh_session_end_button(self._load_handoff_state())

in _refresh_session_end_button(state):
    needs = session_needs_handoff(state)
    for btn_attr, pady_val in SESSION_END_BUTTON_ATTRS:
        button = getattr(self, btn_attr, None)
        if button exists:
            if needs:
                if not button.winfo_manager():
                    button.pack(side=RIGHT, padx=(0, 3), pady=pady_val)
            else:
                button.pack_forget()

# 3. Verification Proof (tests/test_qa_batch9_library_bar_2026_12_20.py)
- Start active sitting -> open Library at 1087 px:
    assert _library_session_end_btn is packed, directly LEFT of _library_min_btn on the same Y
    assert _library_session_end_btn width & height == _library_min_btn width & height == Study's End & Minimize
    assert all 9 Library buttons + [⏹ End] + [— Minimize] sit cleanly on Row 0 with zero clipping
- End sitting -> refresh:
    assert _library_session_end_btn hides cleanly (winfo_manager() == "")
```
