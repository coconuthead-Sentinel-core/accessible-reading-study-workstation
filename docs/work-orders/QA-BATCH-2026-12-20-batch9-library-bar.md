# Work Order — Batch 9 (`Q49`, Pre-Code Blueprint): Unified Library Top Bar

- **Timestamp:** Sunday, December 20, 2026 · 3:44 AM (America/Chicago)
- **Status:** **IMPLEMENTED & VERIFIED (Batch 9)** — `scripts/ci_test_gate.py` passed (`ran 1424 | failures 0 | errors 0 | skipped 0`) plus live High-DPI `PrintWindow` verification (standalone & docked).
- **Co-Created & Signed By:**
  - **Owner / Product Lead:** Falcon One
  - **Lead Coding Assistant:** Antigravity — call sign **Falcon**
  - **Visual Blueprint Diagram:** **Nano Banana** (Google Imaging Assistant)
- **Branch:** `antigravity/qa-batch9-library-bar-2026-12-20`
- **Owner Authorization:** Option A selected (Rule-of-Three agreement) — queue `Q49` into Batch 9, write pseudocode first, generate crisp Nano Banana blueprint diagram with short tabs and clear writing, and push blueprint to GitHub before coding.

---

## Visual Blueprint (Nano Banana Diagram)

![Sentinel Forge — Unified Library Top Bar Blueprint (Q49)](library-bar-unified-2026-12-20.jpg)

---

## Why We Are Making These Changes Together (4-Sentence Rationale)

During live QA of the Study Workspace and Library windows, the owner compared Library's legacy bottom action bar against Study's unified top bar and identified five inconsistencies: Library's controls sit upside-down at the bottom, an empty legacy `lib_tools` frame wastes vertical space at the top, the Study buttons appear in a scrambled order (`Study Notes → AI Chat → … → Journal` with `Card Grid` missing), taller `10 pt` Library action buttons mix with shorter `9 pt` dark buttons in a non-wrapping frame that clips on narrow windows, and there is no matching top-right `— Minimize` bookend. Moving Library's navigation and action bar cleanly to the top right beneath the `📚 Library` header (replacing the dead empty `lib_tools` strip) restores one consistent top-down reading flow across Main Dashboard, Study Workspace, and Library while actually giving the book list and reader more vertical space. Locking the left seven dark buttons to Study's exact muscle-memory order (`🤖 AI Chat` at slot #1 through `🗂 Card Grid`), placing the three colored Library tools right behind them at the same matched height (`➕ Add files…`, `🧠 Harvest terms`, `🌧 Ambience`), and finishing on the right with the matched `— Minimize` bookend inside a wrapping `_FlowFrame` eliminates clipping at every DPI and window width. This pre-code blueprint, pseudocode, and visual diagram are committed to GitHub first so every future engineer and the rest of Batch 9 build from one unambiguous source of truth.

---

## Scope Statement (`scope-first`)

### In Scope (`Q49`, to be coded once Batch 9 QA walk completes)
1. **Pure kernel (`lyceum/session_front.py`):**
   - Define `LIBRARY_STUDY_TABS` reusing the exact 7 Study tab order (`ai_chat`, `study_notes`, `journal`, `topics`, `glossary`, `commentary`, `grid`) so Study and Library share one single source of truth for tab order and labels.
   - Define `LIBRARY_TOOL_LABELS = ("➕ Add files…", "🧠 Harvest terms", "🌧 Ambience")` and `LIBRARY_BAR_ORDER = LIBRARY_STUDY_TAB_LABELS + LIBRARY_TOOL_LABELS`.
2. **UI wiring (`sentinel_personal_development.py` → `open_library()`):**
   - Remove the dead empty `lib_tools` strip at lines 17456–17461.
   - Remove the legacy bottom `btn_row.pack(side=tk.BOTTOM, fill=tk.X)` bar at lines 17496–17538.
   - Pack a unified top bar container right below the `📚 Library` header (and cleanly below the dock host whenever the floating toolbar docks to `"library"`):
     - Pack right-hand `lib_ctrl` frame (`side=tk.RIGHT`) FIRST holding `[— Minimize]` at matched `width=WINDOW_CTRL_WIDTH`, `padx=4`, `pady=5` (`30 px` height at 100% DPI, DPI-matched at 175% DPI).
     - Pack `lib_bar = _FlowFrame(lib_top, bg=BG_PANEL, hpad=2, vpad=3)` (`side=tk.LEFT, fill=tk.BOTH, expand=True`) holding:
       1. The 7 dark Study navigation tabs in exact Study order (`🤖 AI Chat → 📝 Study Notes → 📅 Journal → 📌 Topics → 📒 Glossary → 📑 Commentary → 🗂 Card Grid`), all uniform `font=("Segoe UI", 9, "bold")`, `padx=6`, `pady=5`.
       2. The 3 colored Library tools right behind them at the exact same height (`font=("Segoe UI", 9, "bold")`, `padx=6`, `pady=5`): `➕ Add files…` (`ACCENT_GREEN`), `🧠 Harvest terms` (`ACCENT_INDIGO`), `🌧 Ambience` (`ACCENT_SLATE`, keeping `self._ambience_btn` + `self._ambience_sync_button()` wired intact).
     - Call `lib_bar.finalize()` so every button settles on Pass 1 with zero clipping or starvation.
   - Keep Search row, folder/drag-and-drop hint, and the two-pane `Book Name` + `Chapters / Pages / Reader` layout untouched underneath (now gaining reclaimed vertical space!).
3. **Verification gates (Batch 9 code sprint):**
   - Headless contract test in `tests/test_session_front.py` proving `LIBRARY_STUDY_TABS` matches Study's 7-tab order 1-for-1 (`AI Chat` at slot #1, `Card Grid` at slot #7).
   - Real-Tk measurement test (100% DPI & 175% DPI) proving:
     - Library top bar sits ABOVE the Search row and two-pane book list (zero bottom button bar, zero empty `lib_tools` strip).
     - All 10 buttons + `— Minimize` sit on 1 crisp row at maximized width with matching button heights, wrapping cleanly without clipping when narrow.
     - Clicking each Library tool (`Add files`, `Harvest terms`, `Ambience`) and Study tab (`AI Chat`..`Card Grid`) remains wired and functional.
   - Live High-DPI `PrintWindow` screenshot of `📚 Library` (both standalone and with floating toolbar docked to Library).

### Out of Scope
- Changing `📂 Open` (already Owner UAT Passed ✅).
- Altering Library's book parsing, Treeview row-height DPI scaling, drag-and-drop import, or Ambience audio engine.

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

LIBRARY_TOOLS = (
    ("add_files", "➕ Add files…"),
    ("harvest",   "🧠 Harvest terms"),
    ("ambience",  "🌧 Ambience"),
)

LIBRARY_BAR_ORDER = tuple(label for _, label in STUDY_DARK_TABS)
                  + tuple(label for _, label in LIBRARY_TOOLS)

# 2. UI Wiring (sentinel_personal_development.py -> open_library())
in open_library():
    build win (Toplevel, title="📚 Library", DnD drop target)
    pack header ("📚 Library" left, stats count right)

    # DELETE legacy empty lib_tools strip (previously wasted space below header)
    # DELETE legacy bottom btn_row (previously upside-down at side=BOTTOM)

    # NEW unified top navigation & Library tools bar (mirrors Study Workspace!)
    lib_top = Frame(win, bg=BG_PANEL, padx=6, pady=2)
    lib_top.pack(side=TOP, fill=X)

    # Right bookend packed FIRST so _FlowFrame never starves Minimize
    lib_ctrl = Frame(lib_top, bg=BG_PANEL)
    lib_ctrl.pack(side=RIGHT, anchor="n", padx=(4, 0), pady=3)
    Button(lib_ctrl, text=WINDOW_MIN_LABEL, width=WINDOW_CTRL_WIDTH,
           command=win.iconify, padx=4, pady=5).pack(side=RIGHT)

    # Wrapping flow bar on the left: 7 dark Study tabs -> 3 colored Library tools
    lib_bar = _FlowFrame(lib_top, bg=BG_PANEL, hpad=2, vpad=3, height=36)
    lib_bar.pack(side=LEFT, fill=BOTH, expand=True)

    for key, label in STUDY_DARK_TABS:
        btn = Button(lib_bar, text=label, bg=BG_INPUT, fg=FG_TEXT,
                     font=("Segoe UI", 9, "bold"), padx=6, pady=5,
                     command=lambda k=key: self._library_open_study_tab(k))
        lib_bar.add(btn)

    # 3 colored Library tools matching Study's 30 px button height
    lib_bar.add(Button(lib_bar, text="➕ Add files…", bg=ACCENT_GREEN, fg=_ink(ACCENT_GREEN),
                       font=("Segoe UI", 9, "bold"), padx=6, pady=5,
                       command=self._library_add_files))
    lib_bar.add(Button(lib_bar, text="🧠 Harvest terms", bg=ACCENT_INDIGO, fg=_ink(ACCENT_INDIGO),
                       font=("Segoe UI", 9, "bold"), padx=6, pady=5,
                       command=self._library_harvest_selected))
    self._ambience_btn = Button(lib_bar, text="🌧 Ambience", bg=ACCENT_SLATE, fg=_ink(ACCENT_SLATE),
                                font=("Segoe UI", 9, "bold"), padx=6, pady=5,
                                command=self._library_ambience_menu)
    lib_bar.add(self._ambience_btn)
    self._ambience_sync_button()

    lib_bar.finalize()

    # Keep path hint, Search entry, and two-pane Book Name / Chapters / Reader below
    pack path_hint, search_row, list_frame (fill=BOTH, expand=True)

# 3. Verification Proof (Batch 9 sprint)
- Assert LIBRARY_BAR_ORDER starts with "🤖 AI Chat" and matches Study's 7 dark tabs 1-for-1
- Assert lib_top.winfo_y() < search_row.winfo_y() < list_frame.winfo_y()
- Assert all 10 buttons share uniform height and Row 0 at maximized width (zero bottom bar)
- Assert zero clipping when Library narrows (whole buttons wrap cleanly via _FlowFrame)
```
