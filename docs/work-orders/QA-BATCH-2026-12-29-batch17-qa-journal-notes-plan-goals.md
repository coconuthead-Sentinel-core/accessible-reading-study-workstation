# Work Order — QA Batch 17: Journal, Study Notes, Primary Task, Intention, Plan Order, Compass & Today's Goals (2026-12-29)

- **Status:** IMPLEMENTED & VERIFIED (`scripts/ci_test_gate.py`: `ran 1506 | failures 0 | errors 0 | skipped 0`; 5 live 175% High-DPI `PrintWindow` captures verified)
- **Branch:** `antigravity/qa-batch17-journal-notes-plan-goals-2026-12-29` (branched off `origin/main` @ `1dde81f`)
- **Owner Authorization:** 2026-12-29 (full Mistral QA Batch Report `#1`, `#3`, `#4`, `#5`, `#6`, `#7`, `#8` Phase 1 + matching Study Notes `🟢 Add` / `🟡 Save` parity fix)
- **Standards Applied:** `classroom-code`, `scope-first`, `shop-defect-laws`, `modern-hci-ux`, `sentinel-fix-log`, `clinical-science-gate`

---

## 1. Scope Statement (`scope-first`)

### In Scope
1. **`#1` Primary task text display & multi-line paste:**
   - Replace single-line `tk.Entry` for Check-In's `One primary task for this session` with a word-wrapping auto-height text field (`_WrappingSingleLineField`, backwards-compatible with `Entry` `get/insert/delete` API and `primary_task_var`).
   - Normalize multi-line clipboard pastes (`\r\n`, `\n`, `\t`, Unicode line breaks -> single spaces) in Check-In primary task and across single-line `tk.Entry` widgets wired through `_attach_clipboard_menu` so pasted text never glues words across line breaks.
   - Allow the floating toolbar Row-2 Focus card to wrap full primary-task text across up to 6 lines without premature ellipsis truncation while preserving 2-row toolbar alignment and existing `toolbar_layout` contracts.
2. **`#2` Priority Table Do Now duplicates:** Already fixed and merged on `origin/main` (`1dde81f`), inherited on this branch.
3. **`#3` Journal + Study Notes `🟢 Add` / `🟡 Save` draft-until-Save parity:**
   - **Journal:** `🟢 Add` (and `+ Today`) opens a fresh blank draft dated today (`_journal_current_id = None`) with **zero** SQLite `INSERT`. Disable 1.2s silent auto-save so typing stays an unsaved draft until `🟡 Save`. `🟡 Save` validates non-empty, runs `INSERT` for a brand-new row (supporting multiple entries on the same day!) or `UPDATE` for an open existing row, refreshes the list, and confirms visibly. Bumping `🟢 Add` with unsaved text protects the draft with a clear status warning instead of silently wiping or saving. Keep helpful fall-through hint when Add is pressed outside active Journal context.
   - **Study Notes:** Fix `_study_notes_save_from_toolbar()` so it calls `self._save_study_notes()` (SQLite `study_note_entries`) instead of legacy `self._save_notes()` (`NOTES_FILE`). Disable 1.5s silent auto-save so typing stays an unsaved draft until `🟡 Save`. `🟢 Add` opens a fresh date-stamped blank draft (`_study_notes_entry_id = None`) with **zero** SQLite `INSERT` (fixing ghost stamp-only empty rows). `🟡 Save` refuses blank/stamp-only drafts visibly, runs `INSERT` for new notes (multiple per day) or `UPDATE` for open notes, preserves QA-11 `clean_title` and QA-12 start-vs-saved status wording. Add `exportselection=False` on both listboxes (`shop-defect-laws` Law 6).
4. **`#4` Intention dialog empty (`NameError: _primary`):**
   - Port verified fix (`3811173`): pre-fill `What will you do?` from `starting_what(loaded_primary_task(self._load_handoff_state() or {}))` instead of undefined `_primary`, plus 3 headless tests and 1 real-Tk dialog-open regression test.
5. **`#5` Quick Start / Focus Block reposition & softer wording:**
   - Keep both `🚀 Quick Start` and `🎯 Focus Block`. Move both cards to the **end** of `open_planning_hub()` (*Plan first, then focus*).
   - Change `lyceum/focus_arrival.py::focus_greeting(True)` and `open_focus_mode()` label from `"Do it now!"` to `"Ready when you are"`.
6. **`#6` Consolidate `Your Compass` & `Goals` (never ask Vision/Why/Methods/Obstacles twice):**
   - Additive migration on `goals`: add `if_then TEXT NOT NULL DEFAULT ''` and `measurement TEXT NOT NULL DEFAULT ''`, and wire both fields cleanly into `🎯 Goals` (`_build_goals_panel`) so `Goals` is ONE complete goal form.
   - Transform `🧭 Your Compass` (`open_v2mom`) into a **Goal Summary (read-only Title / Why / Obstacles + `✎ Edit in Goals` jump) + ONLY the two unique fields (`If-Then plan` and `Measurement`)** backed by the selected `goals` row (while still listing any legacy `v2mom_goals` rows safely and preserving `_delete` inside `open_v2mom` for existing contract gates and zero data loss).
7. **`#7` + `#8` (Phase 1) `✍ Today's Goals` clarity + Persistent Goal Context Label & Per-Goal Daily 10-Step List:**
   - Retitle `"✍ Daily 10 Goals"` -> `"✍ Today's Goals"` across Plan hub, window title, header, and dock label. Clarify `GOALS_INSTRUCTION` in `lyceum/ten_goals_view.py` to explain *why* and how per-goal lists carry over (without `"memory"` or `"already true"`).
   - Add additive table `goal_daily_steps (id, goal_id, entry_date, goals, created_at, updated_at, UNIQUE(goal_id, entry_date))` in `lyceum/db/study_db.py`, keeping `goal_journal` untouched for `goal_id = 0` (`General / All Goals`).
   - Add a persistent Goal context banner (`🎯 Working on: <goal>`) and Goal selector dropdown at the top of `✍ Today's Goals`, saving `active_goal_id` in `HANDOFF_STATE.json` and carrying over each goal's own 10-step list independently.

### Out of Scope (Explicitly Parked)
- Q28 auto-carry (`Check-In` -> `Focus` -> `Do Now`) — stays as-is.
- `Undock` fallback button — stays as-is.
- Local `Save` in `Daily actions` — stays as-is.
- Idea Vault A–E letters vs Priority Table quadrant letters — parked.
- Per-screen handoff form — declined.
- Phase 2 of `#8` (extending persistent goal banner to Plan, Treasury, Track, Check-In) — deferred until Phase 1 is verified by owner.
- Treasury 6-pillar overhaul & Library FTS5 — deferred to future batches.

### Acceptance Criteria
- Pure kernels (`lyceum/paste_norm.py`, `lyceum/draft_state.py`, `lyceum/focus_arrival.py`, `lyceum/ten_goals_view.py`, `lyceum/toolbar_layout.py`, `lyceum/db/study_db.py`) pass headless unit tests BEFORE UI wiring.
- Real-Tk tests (using `gui_base._shared_root()` and `temp_study_db()`) prove all 7 items on real Tk widgets.
- Live 175% High-DPI `PrintWindow` screenshots visually confirm Check-In, Journal/Study Notes, Plan Hub, Your Compass, and Today's Goals have zero clipping or overlap.
- Full `scripts/ci_test_gate.py` under `%LOCALAPPDATA%\Programs\Python\Python313\python.exe` with isolated `USERPROFILE` passes with `failures 0 | errors 0 | skipped 0` (including `test_ip_terms_gate.py` and `NoOwnerUsernameInCommittedDocsTest`).

### Lifecycle Target
- 3–5+ years, single proprietor + AI assistants; Python 3.13 standard library + SQLite only; additive-only migrations; zero breaking schema rewrites.

---

## 2. Normative Pseudocode (Written Before Code)

### `#1` Paste Normalization & Full Focus Card Wrapping
```text
function normalize_single_line_paste(raw):
    if raw is None: return ""
    replace CR+LF, CR, LF, TAB, U+2028, U+2029 with " "
    collapse runs of whitespace to single " "
    return trimmed string

function wrap_focus_full(text, max_width, measure_fn, min_lines=2, max_lines=6):
    clean = collapse whitespace(text)
    if clean is empty: return ("", min_lines)
    greedy word-wrap clean against max_width using measure_fn up to max_lines
    if remaining words exist on line max_lines:
        trim last line to max_width with trailing ellipsis
    rows = max(min_lines, len(lines))
    return ("\n".join(lines), rows)

widget _WrappingSingleLineField(tk.Text):
    configure wrap=WORD, height=2, undo=True
    on <<Paste>>:
        read clipboard text
        clean = normalize_single_line_paste(clipboard)
        if selection exists: delete selection
        insert clean at INSERT
        sync StringVar and auto-resize height in [2..4]
        return "break"
    on <Return> / <KP_Enter>:
        invoke save callback if present and move focus next
        return "break"
    methods get(), insert(index, chars), delete(first, last):
        translate integer 0 -> "1.0" so Entry callers keep working unchanged
```

### `#3` Draft-Until-Save State Machine (Journal + Study Notes Parity)
```text
function is_study_note_blank(title, body, auto_stamp=""):
    if body.strip() != "": return False
    cleaned_title = clean_title(title)
    cleaned_stamp = clean_title(auto_stamp)
    if cleaned_title == "": return True
    if cleaned_stamp != "" and cleaned_title == cleaned_stamp: return True
    return False

function plan_add_action(current_id, is_dirty, is_blank):
    if is_dirty and not is_blank:
        return "warn_unsaved"       # protect typing; NEVER silently save or wipe
    return "open_blank_draft"       # current_id=None, clear box, ZERO SQLite INSERT

function plan_save_action(current_id, is_blank):
    if current_id is None and is_blank:
        return "refuse_empty"       # visible status message, ZERO SQLite INSERT
    if current_id is None:
        return "insert"             # creates brand-new row (multiple per day!)
    return "update"                 # updates open existing row

UI wiring (both Journal and Study Notes):
    - Disable timed background autosave in <<Modified>> handler; set dirty=True only.
    - Toolbar Yellow Save on Study Notes calls _save_study_notes() (NOT _save_notes()).
    - Toolbar Green Add calls plan_add_action():
        warn_unsaved -> announce status; write 0 rows
        open_blank_draft -> set id=None, dirty=False, clear editor, write 0 rows
    - Toolbar Yellow Save calls plan_save_action():
        refuse_empty -> announce status; write 0 rows
        insert -> INSERT new row, set id=new_id, dirty=False, refresh list & announce
        update -> UPDATE open row, set dirty=False, refresh list & announce
```

### `#4` Intention Dialog Pre-Fill
```text
function open_intention_dialog():
    handoff = load_handoff_state() or {}
    what_default = starting_what(loaded_primary_task(handoff))
    initialize bvar = StringVar(value=what_default)
```

### `#5` Plan First, Then Focus
```text
function open_planning_hub():
    build tools list with planning/goal/tracking tools first
    place ("🚀 Quick Start", ...) and ("🎯 Focus Block", ...) at the END of tools

function focus_greeting(block_running):
    if block_running: return "Ready when you are"
    return ""
```

### `#6` Consolidated Goal Form & Summary-Only Compass
```text
migration study_db.init_study_db():
    if "if_then" not in PRAGMA table_info(goals):
        ALTER TABLE goals ADD COLUMN if_then TEXT NOT NULL DEFAULT ''
    if "measurement" not in PRAGMA table_info(goals):
        ALTER TABLE goals ADD COLUMN measurement TEXT NOT NULL DEFAULT ''

UI _build_goals_panel():
    add If-Then plan and Measurement boxes to Goals worksheet (included in load/save/clear/dirty)

UI open_v2mom() ("🧭 Your Compass"):
    left list: load active/saved goals from `goals` table (+ any legacy `v2mom_goals` rows)
    right top: read-only Goal Summary (Goal title, Why, Obstacles) + button "✎ Edit in Goals"
    right bottom: ONLY 2 editable inputs — If-Then plan and Measurement
    Yellow Save: updates (if_then, measurement) on selected `goals` row (or legacy `v2mom_goals` row)
    Red Delete: preserves stored-row confirm + three-way _v2mom_delete contract for legacy rows
```

### `#7` + `#8` (Phase 1) Today's Goals & Per-Goal Daily 10-Step List
```text
migration study_db.init_study_db():
    CREATE TABLE IF NOT EXISTS goal_daily_steps (
        id INTEGER PRIMARY KEY,
        goal_id INTEGER NOT NULL DEFAULT 0,
        entry_date TEXT NOT NULL,
        goals TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        UNIQUE(goal_id, entry_date)
    )

function build_goal_picker_choices(goals_rows):
    choices = [(0, "General / All Goals")]
    for (gid, title) in goals_rows:
        choices.append((gid, first_line(title) or f"Goal #{gid}"))
    return choices

function load_goal_steps(goal_id, today):
    if goal_id == 0:
        today_txt = query goal_journal where entry_date=today
        prev_txt  = query goal_journal where entry_date<today and TRIM(goals)<>'' limit 1
    else:
        today_txt = query goal_daily_steps where goal_id=? and entry_date=today
        prev_txt  = query goal_daily_steps where goal_id=? and entry_date<today and TRIM(goals)<>'' limit 1
    return reference_text(today_txt, prev_txt)

function save_goal_steps(goal_id, today, text):
    if goal_id == 0: upsert goal_journal(entry_date=today)
    else: upsert goal_daily_steps(goal_id=goal_id, entry_date=today)

UI open_ten_goals() ("✍ Today's Goals"):
    restore active_goal_id from HANDOFF_STATE.json (fallback 0 if missing/deleted)
    show persistent banner "🎯 Working on: <goal>" + Goal dropdown picker
    on goal switch: persist active_goal_id, update banner, reload that goal's 10-step list
    on check-off / save: persist to that goal's list and archive with active goal label
```
