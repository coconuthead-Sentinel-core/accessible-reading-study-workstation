# Work Order — Batch 16 (`Q56`–`Q77`): Universal Follow-Me Floating Toolbar, Campus CS/HCI Standards Skill, Dashboard/Plan/Track Responsive Overhaul & Clean IP Scrub

- **Timestamp:** Wednesday, December 23, 2026 · 9:15 AM (America/Chicago)
- **Status:** **IMPLEMENTED & VERIFIED (Batch 16 — `ran 1467 | failures 0 | errors 0 | skipped 0` + 9/9 live 175% High-DPI `PrintWindow` Follow-Me captures verified — awaiting Owner Live UAT)**
- **Co-Created & Signed By:**
  - **Owner / Product Lead:** Falcon One
  - **Lead Coding Assistant:** Antigravity — call sign **Falcon**
  - **Visual Blueprint Diagram:** **Nano Banana** (Google Imaging Assistant)
- **Branch:** `antigravity/qa-batch16-campus-ux-follow-me-toolbar-2026-12-23`
- **Owner Authorization:** Explicit owner live QA walkthrough across **Check-In**, **City Gates**, **Goals**, all **13 `📋 Plan` drawers**, and read-only campus-curriculum & IP audits of **`📊 Track`**, **`💰 Treasury`**, **`📚 Library`**, and default reward quotes (2026-12-22 – 2026-12-23). All recommendations reviewed and approved by Falcon One via Rule-of-Three decisions (`Q56` Choice 1, `Q64` Option A, `Q66` Universal Follow-Me, `Q67` Choice A, `Q70` `modern-hci-ux` skill, `Q71`/`Q74` Microsoft To Do Master–Detail Choice A, `Q72`/`Q73`/`Q75`/`Q76`/`Q77` approved).

---

## Visual Blueprint (Schematic)

![Sentinel Forge — Batch 16: Follow-Me Toolbar & Campus UX Blueprint](batch16-campus-ux-follow-me-toolbar-2026-12-23.jpg)

---

## Why We Are Making These Changes Together (4-Sentence Rationale)

Walking every Dashboard, Plan, and Track window live on 175% High-DPI surfaced one shared root cause across twenty-two tickets (`Q56`–`Q77`): secondary windows lacked universal Floating Toolbar docking and explicit room-action contracts (letting background Study Notes hijack `🟢 Add` clicks, leaving redundant bottom CRUD buttons everywhere, and stranding orphaned `delete` helpers in four drawers), while hard-coded pixel widths, missing `<MouseWheel>` bindings, non-atomic saves, `-topmost` slideshow locks, and leftover trademarked self-help names broke Windows Fluent 2, WCAG 2.2 AA, and Microsoft Store readiness. Encoding modern university CS/HCI textbooks, Microsoft Fluent 2 / Windows App Guidelines, Nielsen's 10 Heuristics, and WCAG 2.2 AA into a permanent `.claude/skills/modern-hci-ux/SKILL.md` rule ensures every future screen follows classroom standards from day one. Adding a UI-free pure core (`lyceum/room_dock.py`) plus explicit `_register_dockable_room()` Follow-Me docking makes the Floating Toolbar move smoothly to whichever dockable room you click (respecting `⇱ Undock` and skipping calm no-toolbar rooms like Focus Block and the Vision slideshow), eliminates redundant CRUD buttons in favor of one consistent Traffic Light home base, and fixes every scrollbar, frozen width, contrast bug, missing right-click Paste menu, and IP/trademark label across Dashboard, Plan, Track, and `reward_engine.py`. Verifying the pure core headless first, guarding every UI path with real-Tk tests (`gui_base._shared_root()`), capturing live 175% High-DPI `PrintWindow` screenshots, and passing `scripts/ci_test_gate.py` with zero skips keeps the whole suite clean while leaving Batch 17 (`💰 Treasury` 6-pillar consolidation) and Batch 18 (`📚 Library` digital-library FTS5 & bookmarks) neatly scoped next.

---

## Scope Statement (`scope-first`)

### In Scope (Batch 16 — `Q56`–`Q77` + Campus Skill + Non-Treasury IP Scrub)
1. **Permanent Skill (`Q70`):**
   - Create `.claude/skills/modern-hci-ux/SKILL.md` (Sharp/Preece/Rogers *Interaction Design* 6th ed., Norman *Design of Everyday Things*, Shneiderman *Designing the User Interface* 6th ed., Nielsen 10 Heuristics, Microsoft Fluent 2 / Windows App Design, WCAG 2.2 AA, Stephen Few *Information Dashboard Design*, atomic SQLite transactions, safe non-destructive delete, Microsoft Store policy & clean IP rules) and register it in `AGENTS.md`.
2. **Pure Core (`lyceum/room_dock.py`, `lyceum/util.py`, `lyceum/first_screen.py`, `lyceum/reward_engine.py`):**
   - `lyceum/room_dock.py`: pure UI-free functions (`NON_DOCKABLE_ROOMS`, `should_auto_dock`, `resolve_traffic_light_owner`, `pick_focus_task`, `normalize_habit_inputs`, `format_goal_row_label`, `sort_time_log_bars`, `format_city_gates_lowest_prefix`, `build_goal_checkoff_record`).
   - `lyceum/util.py`: strip duplicate `"After I"` / `"I will"` prefixes in `habit_formula()` via `normalize_habit_inputs()`.
   - `lyceum/first_screen.py`: clarify North Star / Season Goal prompt wording + replace trademarked 4DX `"Daily lead measures"` / `"Add lead measures"` with plain-English **`Daily actions`** / **`Add daily actions`**.
   - `lyceum/reward_engine.py`: replace living-author trademarked defaults (`"Discipline equals freedom."`, `"Eat that frog!"`, `"Do it now!..."`) with public-domain classical wisdom (Marcus Aurelius, Seneca, Aristotle, proverbs) and original Sentinel lines, keeping exact tier counts (`3 STANDARD`, `3 UNCOMMON`, `2 RARE` = 8) and non-empty verified sources.
3. **Universal Follow-Me Floating Toolbar & Anti-Hijack Contract (`Q59`, `Q62`, `Q66`):**
   - Add explicit `_register_dockable_room(key, win, actions=None)` registry with debounced `<FocusIn>` auto-dock (respects explicit `⇱ Undock`, never docks onto `NON_DOCKABLE_ROOMS` such as `Focus Block` or `Your Vision` slideshow).
   - Fix `_study_add_from_toolbar`, `_study_notes_save_from_toolbar`, and `_study_notes_remove_from_toolbar` to require `_ftb_should_act_on(self._study_win, "study")` so an open background Study Notes window NEVER steals Traffic Light clicks from Goals, Plan, or Track (`Q62`).
   - Route Traffic Light `🟢 Add`, `🟡 Save`, and `🔴 Delete` through `_ftb_room_actions` when docked to a registered room, with visible feedback and breadcrumbs on every decline (Shop Defect Law 3).
4. **Main Dashboard (`Check-In`, `City Gates`, `Goals` — `Q56`–`Q63`):**
   - **Pinned Main Room Tab Bar** above the vertical scroll canvas + sync top-left room header subtitle when switching between `Check-In`, `City Gates`, and `Goals` (`Q63`).
   - **Check-In (`Q56`, `Q57`):** Honor user's chosen reading font (`OpenDyslexic`, etc.) in `_ask_text`; clarify `Purpose` as overarching North Star / Season Goal (keeping `🎯 Focus` for today's sitting); subtle `#334155` idle borders on inputs; replace `Daily lead measures` with `Daily actions`; avoid triple-repeated `Today's task` visually while preserving `opening_task` / `leftover_line` / `count_do_items` contract; clean archive button alignment.
   - **City Gates (`Q58`):** Separate `target` and `base` chart labels so they never collide; responsive `<Configure>` wraplength on `info` & `prog_var`; rename `Roundness over time` → `City Gates over time`; clean tied `(at N/10)` wording.
   - **Goals (`Q60`–`Q62`):** Attach right-click clipboard menu to `target_e` and `day_e`; wire `goals` Traffic Light (`🟢 Add` = `_clear_form`, `🟡 Save` = `_save_goal`, `🔴 Delete` = `_delete_goal`) and remove redundant bottom-left `+ New` / `💾 Save` / `🗑 Delete`; add Gate icon + crisp solid dot (`●`) to list rows; add clickable **`All areas`** toggle beside `Showing:`; wrap status summary cleanly.
5. **All 13 Plan Drawers (`Q64`–`Q69`, `Q71`–`Q76`):**
   - **`Priority Table` (`Q64` Option A):** Follow-Me dock + `🟡 Save`; keep `Focus timer` (`25 min`, `00:00`, `▶ Timer`) + `✓ Done line`; remove `+ Add line`, `− Remove line`, stray `⏱ Time Log`, duplicate `Active sitting` bar & `PRIORITY MATRIX` sign.
   - **`Weekly Schedule` (`Q65`):** Auto-appearing vertical scrollbars + `<MouseWheel>` on all 7 day columns; clipboard menu on day input; remove duplicate `PLANNER` sign; Follow-Me dock.
   - **`Idea Vault` (`Q66`):** Rename `🧠 Idea Vault`; Follow-Me dock + Traffic Light; remove right-edge clipped `➕ Add`; add clipboard menu; drop duplicate `"This sitting:"`; pack row `Schedule` / `Done` buttons right-first.
   - **`Quick Start` / `Focus Block` (`Q67` Choice A):** Wire `_focus_pick_task()` to `pick_focus_task()` fallback (`Idea Vault` → `Priority Table Do Now` → `Check-In primary task`); keep calm no-toolbar sprint room with `[30 min]` + `[▶ Start]`; remove redundant `[✕ Exit]`.
   - **`Your Compass` (`Q68`):** Scrollable canvas + `<MouseWheel>` wrapping all 6 fields (exposing `If-Then` + `Measurement`); Follow-Me dock + Traffic Light; remove `+ New goal` / `Delete` / `Save goal`; clipboard menus + `exportselection=False`.
   - **`Daily 10 Goals` (`Q69`):** Bind `<Configure>` canvas width + responsive instruction wrap; add `☐` check-off-to-archive button per line (archives win into history + clears slot with confirmation); clipboard menu on all 10 entries; Follow-Me dock + Traffic Light; remove `💾 Save today's goals`.
   - **`Step Checklists` (`Q71` Choice A):** Follow-Me dock + Traffic Light (restoring safe `🔴 Delete` with confirmation); keep left-sidebar `+ New checklist`, remove `+ Add step`; bind `<Configure>` on progress bar, canvas width, wraplengths + `<MouseWheel>`; plain English (no `(Z)`/`(B)`); clipboard menu + `exportselection=False`.
   - **`Weekly Roles` (`Q72`):** Follow-Me dock + Traffic Light (restoring safe `🔴 Delete`); remove `➕ Add role`; move `◀ Prev | This Week | Next ▶` up to top header & remove footer; wrap save in `_db_transaction()`; clipboard + mic target; add `☐` check-off on weekly goals; match `⚖️ Weekly Roles` icon & plain English (remove `Quadrant II`).
   - **`Habits` (`Q73`):** Follow-Me dock + Traffic Light; remove `+ Stack this habit`; bind `<Configure>` canvas width + `scrollregion` + `<MouseWheel>`; variable-trace live preview + double-prefix guard; clipboard menu on all 4 boxes; `_ink(ACCENT_GREEN)` contrast on `✓ today`; match title `🔁 Habits`.
   - **`Reverse Map` (`Q74` Choice A):** Rename `⏪ Reverse Map`; Follow-Me dock + Traffic Light (restoring safe `🔴 Delete`); keep left `+ New plan`, remove `+ Add`; fix right-edge clipping, frozen widths, `<MouseWheel>`, timeline resize; use `_dates.normalise()`; clipboard menu + `exportselection=False` + `_ink(ACCENT_GOLD)`.
   - **`Vision Board` (`Q75`):** Rename `🌤 Vision Board` + honest non-pseudoscience copy; Follow-Me dock + Traffic Light (selectable cards + safe `🔴 Delete`); remove `🖼 Add images`; remove `-topmost` from `_play_vision()` + pack bottom bar FIRST; `parent=win` + `*.webp` + copy imported images into safe `vision_board/` folder + visible feedback; responsive full-width cards + `<MouseWheel>` + clipboard/mic on captions.
   - **`Job Ready` (`Q76`):** Match `💼 Job Ready` title; Follow-Me dock + Traffic Light; remove `💾 Save check-in`; responsive full-width scrollable layout + `<MouseWheel>`; solid badge dot + reflowing wraplengths + readable meter ink.
6. **Track Hub & 4 Store-Safe Pillars (`Q77`) + Misc IP Scrub:**
   - Trim `open_track_hub` cards to the **4 Store-safe pillars**: **`⏱ Time Log`**, **`🪞 Evening Check-In`**, **`📅 Daily Streaks`**, **`🚫 Focus Boundaries`** *(keep `open_lead_lag` & `open_password_strength` methods intact in code so existing smoke tests remain green)*.
   - **`⏱ Time Log`:** Follow-Me dock + Traffic Light; sorted horizontal bar visualization (Stephen Few clarity) + recent entries list where `🔴 Delete` removes a misclicked entry; reflowing wraplengths.
   - **`🪞 Evening Check-In`:** Unify window title from `After-Action Review` → `🪞 Evening Check-In`; Follow-Me dock.
   - **`📅 Daily Streaks`:** Rename window `📅 Daily Streaks` & button `🔁 Open Habits`; Follow-Me dock; reflowing wraplengths.
   - **`🚫 Focus Boundaries`:** Rename `🚫 Focus Boundaries`; Follow-Me dock; `exportselection=False` + clipboard menu; clear Store-safe boundary note on optional admin `hosts` toggle.
   - Settings dialog (`L34357`): `"Duration (Pomodoro length):"` → `"Focus block length (minutes):"`.

### Out of Scope (Cleanly Queued — Do Not Mix Into Batch 16)
- **Batch 17:** `💰 Treasury` Personal Finance 101 6-pillar consolidation (Option A locked in — keeping all existing user DB rows intact).
- **Batch 18:** `📚 Library` Digital-Library CS upgrades (Windows `vista` Treeview header fix, persistent Resume Last Page / `% Read` bookmarks, SQLite FTS5 full-text book search).

---

## Pseudocode (Written Before Code — `classroom-code` & `sentinel-fix-log`)

```text
# ==============================================================================
# 1. PURE CORE MODULE: lyceum/room_dock.py (zero Tk imports)
# ==============================================================================

NON_DOCKABLE_ROOMS = frozenset({"focus_mode", "vision_slideshow"})

function should_auto_dock(room_key: str, user_undocked: bool,
                          current_dock_key: str) -> bool:
    if user_undocked: return False
    if not room_key or room_key in NON_DOCKABLE_ROOMS: return False
    return room_key != current_dock_key

function resolve_traffic_light_owner(dock_key: str,
                                     registered_keys: set[str],
                                     study_visible: bool,
                                     dashboard_visible: bool) -> str:
    # Explicit registered dock target ALWAYS wins over background Study Notes!
    if dock_key and dock_key in registered_keys:
        return dock_key
    if dock_key == "study" and study_visible:
        return "study"
    if dashboard_visible:
        return "dashboard"
    if study_visible:
        return "study"
    return "none"

function pick_focus_task(idea_tasks: list[str],
                         do_now_tasks: list[str],
                         session_primary_task: str) -> tuple[str, str]:
    # Returns (task_text, source_label) using 3-tier smart fallback:
    for item in idea_tasks:
        if item.strip(): return (item.strip(), "Idea Vault")
    for item in do_now_tasks:
        if item.strip(): return (item.strip(), "Priority Table (Do Now)")
    if (session_primary_task or "").strip():
        return (session_primary_task.strip(), "Check-In primary task")
    return ("", "")

function normalize_habit_inputs(cue: str, behavior: str) -> tuple[str, str]:
    # Strip repeated leading "After I" / "After" from cue and "I will" from behavior
    # case-insensitively so habit_formula() never prints "After I After I ... I will I will ..."
    clean_cue = strip_repeated_prefix(cue, ("after i ", "after "))
    clean_beh = strip_repeated_prefix(behavior, ("i will ", "will "))
    return (clean_cue, clean_beh)

function format_goal_row_label(area_icon: str, status_token: str,
                               title: str) -> str:
    # Uses crisp solid dot ● (never fuzzy hatched circle) + Gate icon + concise title
    return f"{area_icon} ● {title.strip()}"

function sort_time_log_bars(rows: list[tuple[str, float]],
                            max_bars: int = 8) -> list[dict]:
    # Aggregate by category, sort descending by minutes, compute % share + bar ratio (0..1)
    # Follows Stephen Few (Information Dashboard Design): horizontal bars sorted by value.

function format_city_gates_lowest_prefix(lowest_names: list[str],
                                         lowest_score: int) -> str:
    # Returns clean grammar for 1, 2, or N tied gates, e.g. "(at 2/10)"

function build_goal_checkoff_record(goal_text: str, slot_num: int,
                                    date_str: str) -> dict:
    # Pure payload for Daily 10 Goals check-off -> archive row + cleared slot text.

# ==============================================================================
# 2. PURE CORE UPDATES: lyceum/util.py, lyceum/first_screen.py, lyceum/reward_engine.py
# ==============================================================================

in lyceum/util.py::habit_formula(cue, behavior, location="", time_of_day=""):
    c, b = room_dock.normalize_habit_inputs(cue, behavior)
    # Build "After I <c>, I will <b> [at <time>] [in <location>]."

in lyceum/first_screen.py:
    purpose_prompt() -> "Your overarching North Star (season or life goal — today's sitting lives in Focus):"
    score_line(done, total):
        if total == 0: return "Add daily actions"
        ...
    measures_button() -> "Daily actions"

in lyceum/reward_engine.py::DEFAULT_REWARDS:
    Replace living-author trademarked lines ("Discipline equals freedom.",
    "Eat that frog!", "Do it now!...") with public-domain classical quotes
    (Marcus Aurelius, Seneca, Aristotle, proverbs) + original Sentinel lines.
    Preserve exact 8-item counts: 3 STANDARD, 3 UNCOMMON, 2 RARE; every item sourced.

# ==============================================================================
# 3. UNIVERSAL FOLLOW-ME FLOATING TOOLBAR & DISPATCH (sentinel_personal_development.py)
# ==============================================================================

init state:
    self._ftb_registered_rooms = {}   # key -> window
    self._ftb_room_actions = {}       # key -> {"add": fn, "save": fn, "delete": fn, "title": str}
    self._ftb_dock_after_id = None

method _register_dockable_room(self, key: str, win, actions: dict | None = None):
    self._ftb_registered_rooms[key] = win
    if actions is not None:
        self._ftb_room_actions[key] = actions
    # Bind debounced <FocusIn> on win (skipping if user clicked Undock or win destroyed)
    # Clean up registry entries on <Destroy> (identity-checked: event.widget is win)
    # Immediately dock if toolbar is open and not explicitly undocked

in _floating_toolbar_dock_to(self, target_key):
    Look up target_key in self._ftb_registered_rooms first, then built-in window_map.

in _study_add_from_toolbar / _study_notes_save_from_toolbar / _study_notes_remove_from_toolbar:
    # CRITICAL Q62 FIX: only handle Study when Study IS the docked/active target!
    if not self._ftb_should_act_on(getattr(self, "_study_win", None), "study"):
        return False

in _ftb_action_add / _ftb_action_save / _ftb_action_remove:
    1. Check active registered room via resolve_traffic_light_owner(...)
    2. If docked to a registered room that defines an explicit handler for add/save/delete
       and its window still exists: invoke that contract handler and return!
    3. Otherwise run existing study/dashboard/library/prompts/review fallbacks.
    4. Never silently decline: log breadcrumb + show friendly status message.

# ==============================================================================
# 4. MAIN DASHBOARD, PLAN (13 DRAWERS) & TRACK (4 PILLARS) UI WIRING
# ==============================================================================

- Main Dashboard:
  * Pack Room Tab Bar ABOVE scroll canvas so tabs stay pinned while scrolling (Q63).
  * Update header room subtitle when switching Check-In / City Gates / Goals.
  * _ask_text: apply self._study_legibility_spec()["family"] so OpenDyslexic works on Purpose edit.
  * Check-In: subtle #334155 idle border on inputs; rename Daily lead measures -> Daily actions;
    keep opening_task/leftover_line/count_do_items contract while avoiding triple Today's task box.
  * City Gates: separate target/base label y-offsets; responsive wraplengths; "City Gates over time".
  * Goals: attach clipboard menu to target_e & day_e; register Traffic Light (add/save/delete)
    and remove redundant bottom +New / Save / Delete buttons; Gate icon + solid dot on rows;
    clickable "All areas" filter reset beside "Showing:".

- Plan Drawers:
  * Priority Table (Option A): register dock + Save; keep Focus timer + Done line; remove
    +Add line, -Remove line, stray Time Log, duplicate Active sitting & PRIORITY MATRIX signs.
  * Weekly Schedule: register dock; add auto vertical scrollbar + <MouseWheel> to all 7 day columns;
    clipboard menu on day input; drop duplicate PLANNER sign.
  * Idea Vault: rename "🧠 Idea Vault"; register dock + Traffic Light; remove right-edge +Add;
    clipboard menu; drop duplicate "This sitting:"; pack row buttons right-first.
  * Quick Start / Focus Block (Choice A): wire pick_focus_task() fallback; remove redundant Exit;
    stay in NON_DOCKABLE_ROOMS for calm distraction-free sprint.
  * Your Compass: wrap 6 fields in scrollable canvas + <MouseWheel>; register dock + Traffic Light;
    remove +New goal / Delete / Save goal; clipboard menus + exportselection=False.
  * Daily 10 Goals: bind <Configure> canvas width + wrap; add ☐ check-off-to-archive button per row;
    clipboard menus; register dock + Traffic Light; remove Save today's goals button.
  * Step Checklists (Choice A): register dock + Traffic Light (restoring safe Delete w/ confirm);
    keep left +New checklist, remove +Add step; bind <Configure> on canvas/bar/wraps + <MouseWheel>;
    plain English (no (Z)/(B)); clipboard menu + exportselection=False.
  * Weekly Roles: register dock + Traffic Light (restoring safe Delete); remove +Add role;
    move ◀ Prev | This Week | Next ▶ to top header; atomic _db_transaction() save; clipboard + mic;
    ☐ check-off on weekly goals; match "⚖️ Weekly Roles" & plain English (no Quadrant II).
  * Habits: match "🔁 Habits"; register dock + Traffic Light; remove +Stack this habit;
    responsive canvas width + <MouseWheel>; trace-driven live preview + double-prefix guard;
    clipboard menus; _ink(ACCENT_GREEN) on ✓ today.
  * Reverse Map (Choice A): rename "⏪ Reverse Map"; register dock + Traffic Light (restoring safe Delete);
    keep left +New plan, remove +Add; responsive widths + <MouseWheel>; _dates.normalise();
    clipboard + exportselection=False + _ink(ACCENT_GOLD).
  * Vision Board: rename "🌤 Vision Board" + honest copy; register dock + Traffic Light (selectable
    cards + safe Delete); remove Add images button; remove -topmost on _play_vision() & pack bottom
    bar FIRST; parent=win + *.webp + copy imported files into vision_board/ + visible feedback;
    responsive widths + <MouseWheel> + clipboard/mic on captions.
  * Job Ready: match "💼 Job Ready"; register dock + Traffic Light; remove Save check-in;
    responsive scrollable cards + <MouseWheel>; solid dot + high-contrast meter label.

- Track Hub & Pillars:
  * open_track_hub: 4 Store-safe cards (Time Log, Evening Check-In, Daily Streaks, Focus Boundaries);
    keep open_lead_lag & open_password_strength methods in code for backward compatibility.
  * Time Log: register dock + Traffic Light; sorted horizontal bar breakdown + recent entries
    list with 🔴 Delete undo; reflowing wraplengths.
  * Evening Check-In: unify window title "🪞 Evening Check-In"; register dock.
  * Daily Streaks: rename "📅 Daily Streaks" + button "🔁 Open Habits"; register dock; responsive wraps.
  * Focus Boundaries: rename "🚫 Focus Boundaries"; register dock; exportselection=False + clipboard;
    clear Store-safe note on optional admin hosts toggle.
  * Settings: "Duration (Pomodoro length):" -> "Focus block length (minutes):".
```

---

## Verification Plan

1. **Headless Pure Core Tests (`tests/test_qa_batch16_campus_ux_2026_12_23.py`):** Green BEFORE editing UI.
2. **Real-Tk Integration & Static Gates (`gui_base._shared_root()`):**
   - Follow-Me auto-dock across Goals, Plan drawers, and Track drawers (respecting `Undock`, excluding `Focus Block` & `Your Vision`).
   - Anti-hijack test: open Study Notes in background + Goals active → Traffic Light `Add`/`Save`/`Delete` acts ONLY on Goals, never adds a stray Study note (`Q62`).
   - Verify right-click clipboard menus on Goals dates, Weekly Roles atomic transaction, Daily 10 Goals check-off archive, Vision Board no-`-topmost` + local image copy, and Track 4-pillar hub + Time Log horizontal bars + undo delete.
   - Update affected legacy tests (`test_first_screen.py`, `test_goals_worksheet_survives.py`, `test_goal_matrix_decline.py`, `test_batch2_doors_and_flags.py`, `test_wo010_sprint.py`) cleanly without weakening any regression guard.
3. **Live Windows 175% High-DPI `PrintWindow` Verification:** Capture and visually inspect updated screens before finalizing.
4. **Full CI Test Gate:** `%LOCALAPPDATA%\Programs\Python\Python313\python.exe scripts/ci_test_gate.py` with isolated `USERPROFILE` — **`0` failures, `0` errors, `0` skipped**.

---

## Verification Evidence (2026-12-23)

- **Headless Pure Core & Real-Tk Suite (`tests/test_qa_batch16_campus_ux_2026_12_23.py`):** 15/15 passing (10 pure-core + 5 real-Tk integration).
- **Updated Legacy Contract Tests (`test_first_screen.py`, `test_focus_arrival.py`, `test_goal_matrix_decline.py`, `test_goals_worksheet_survives.py`, `test_wo010_sprint.py`, `test_w01_draft_survives_delete.py`, `test_goal_delete_speaks.py`, `test_batch3_real_render.py`, `test_qa_batch5_2026_12_19.py`):** All passing with behavioral invariants preserved.
- **Live 175% High-DPI `PrintWindow` Captures (9/9 visually inspected):** `Check-In`, `Goals`, `Priority Table`, `Daily 10 Goals`, `Step Checklists`, `Habits`, `Job Ready`, `Track Hub`, and `Time Log` — 9/9 Follow-Me docked cleanly in 2 toolbar rows (~1033–1056 px), zero clipping, zero hatched hint emojis, zero blank toolbar slabs.
- **Full Zero-Skip CI Gate (`scripts/ci_test_gate.py`):** **`ran 1467 | failures 0 | errors 0 | skipped 0`** (`394.14 s`, Python 3.13, isolated `USERPROFILE`).
