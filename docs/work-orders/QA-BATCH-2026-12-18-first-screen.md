# Work Order — First-Screen QA Batch & Room Flow (2026-12-18)

- **Branch:** `antigravity/qa-first-screen-batch-2026-12-18` (branched from `antigravity/toolbar-groups-redesign` `e35b5bb`)
- **Owner authorization:** Authorized 2026-12-18 after walking Screens 1–7 together (`qa_walk_2026-12-18.md`, defects `Q1`–`Q23` + owner design decisions).

## Scope Statement

Fix every defect logged during the 2026-12-18 first-screen QA walk (`Q1`–`Q23`) and apply the owner's three explicit design decisions:
1. **Session End:** Drop the unused `Tasks remaining / unfinished` box (3-box form matching `Last session` 1:1), remove `grab_set()`, enroll all 3 inputs in mic/read/clipboard/toolbar-Save, remove the nearly empty top `session_bar` strip, and place `⏹ End session` inside the Study Workspace (plus conditional fallback on Session setup when a sitting is open).
2. **Real Archive (Option B):** Keep saving leftover Do Now / Planner lines into `archived_work` inside one atomic SQLite transaction, hide `Archive leftover work` whenever leftovers are `0`, and add a `🗃 View archive` viewer dialog to browse, restore, delete, or empty archived work.
3. **Room Flow & Focus Timer:** Remove the phantom invisible `Timer (min): 25` from Session setup (adding an optional, visible Focus Timer right on the Matrix toolbar instead), unify the top room bar into strict left-to-right order (`Session setup → Wheel of Life → Goals → Planning → Treasury → Track → Study`) with no `More rooms:` footer and no `"Treasury follows Ideas."` gate, and place `🎯 Matrix` and `🗓 Planner` at the top of `📋 Planning`.
4. **Global & First-Screen Defects:** Fix `_ink()` (`light="#ffffff"` so WCAG 2.1 AA ink measurement works across every bright fill), fix Purpose box (`_ask_text`: mic/read enrollment, toolbar commit hook, `<KP_Enter>`, left-aligned prompt, padding), fix Scoreboard & Lead Measures (`_open_scoreboard_editor`: mic/read enrollment, `<KP_Enter>`/`<Escape>`, responsive subtitle wrap, entry padding; `_scoreboard_card`: WCAG ink + keyboard toggle), fix Session setup (`Today's task` reflow, `loaded_primary_task` persistence on relaunch, read-only mic guard, `Session notes` scrollbar + padding + toolbar Save flush, read-only clipboard menu gating, visible error on `_begin`, remove dead empty `topbar`, update stale Tip icon).

## Out of Scope

- No changes to the five-group floating toolbar (`e35b5bb`).
- No companion/gamification additions from `sentinel_companion_game_study.md` (parked for after QA).
- No changes to `Wheel of Life`, `Goals` internals, `Treasury` calculators, or `Track` internals beyond wiring their top-bar doors and global `_ink()`.

## The Four Lines

- **What breaks right now:** Clicking `Session End` freezes the floating toolbar and drops box #2; Purpose and Lead Measures ignore Voice note / Read; edited primary task is overwritten on relaunch; clicking `Last session` then Voice note silently drops dictation; `Session notes` clips with no scrollbar; `archived_work` is write-only with no viewer; `Timer (min): 25` starts an invisible unstoppable countdown; `_ink()` falls back to white on green/bright buttons; and `Planning`/`Treasury` are split off the room bar.
- **What changes:** Extend pure kernels (`lyceum/archive_counts.py`, `lyceum/session_front.py`), fix `_ink()`, repair `Q1`–`Q23` across Purpose, Session End, Scoreboard, Session setup, Archive viewer, and Planning/Matrix, and unify the top navigation bar in left-to-right turn order.
- **How we prove it:** Headless kernel tests + real-Tk regression tests (`tests/test_qa_batch_2026_12_18.py` using `gui_base._shared_root()`) + full `scripts/ci_test_gate.py` (`0` failures, `0` errors, `0` skips) + live visual/functional verification script.
- **What stays untouched:** Five-group floating toolbar layout, SQLite schema/live DB (`study.db`), existing FSRS/Money/Wheel/Goals logic, and `origin/main` (pushed to `antigravity/` branch).

## Pseudocode (Stage 2)

```text
# 1. Pure kernels (UI-free)
lyceum/archive_counts.py:
  has_leftover_work(open_tasks, do_lines) -> open_tasks > 0 or do_lines > 0
  format_archive_row(source, body, archived_at) -> "[Do Now|Planner] YYYY-MM-DD — snippet"
  restore_do_now_line(existing_body, archived_line) -> append line if not already present (case/space normalized)
  archive_viewer_summary(count) -> "Archived items: N" / "Archive is empty."

lyceum/session_front.py:
  loaded_primary_task(state) -> (state["session_primary_task"] or state["next_session_primary_task"] or "").strip()
  is_writable_mic_target(widget_state) -> str(widget_state).lower() not in ("disabled", "readonly")
  NAV_DOOR_ORDER = ("start", "wheel", "goals", "planning", "treasury", "track", "study")

# 2. Shell fixes
_ink(background):
  call _contrast.ink_for(background, light="#ffffff", dark=BG_DARK)

_ask_text:
  anchor="w" + <Configure> wrap reflow on prompt label
  Text gets padx=10, pady=8
  _attach_clipboard_menu(..., track_for_mic=True)
  register self._ftb_inline_input = _ok (clear in finally/destroy)
  confirm button labeled "💾 Save", bind <Return> AND <KP_Enter>

session_bar + Session End:
  remove empty top session_bar strip (and duplicate date)
  place ⏹ End session on Study workspace tabbar + conditional Session setup action row
  _refresh_session_end_button(state) shows/hides BOTH buttons together
  open_session_end_wizard:
    NO grab_set()
    3 fields only: completed, blockers, next_task (drop remaining)
    each field gets _attach_clipboard_menu(..., track_for_mic=True) and padding
    register _ftb_inline_input = _save (cleared on _close)
    on _save: write handoff, sync session_primary_task = next_task, refresh UI

Scoreboard & Daily lead measures:
  _scoreboard_card: use _ink(ACCENT_GREEN) when done, takefocus=1, bind <Return>/<Space>
  _open_scoreboard_editor: track_for_mic=True, register _ftb_inline_input=_save,
    bind <Return> + <KP_Enter> + <Escape>, <Configure> wrap reflow on subtitle/warning,
    inner padding wrapper on Entry boxes
  remove dead empty topbar frame; update bottom Tip text to reference yellow Save beacon

Session setup + Option B Real Archive:
  wrap Today's task and leftover label with <Configure> reflow
  _archive_leftover uses ONE atomic _db_transaction()
  pack "Archive leftover work" ONLY when has_leftover_work(open_n, do_n)
  add "🗃 View archive" button -> _open_archived_work_viewer() (list, Restore, Delete, Empty, Close)
  load primary_task_var via loaded_primary_task(state)
  wrap notes_text with Scrollbar + padx=10, pady=8; wire <Control-s> and _session_setup_save_from_toolbar
  flush pending _save_after on root WM_DELETE_WINDOW
  _attach_clipboard_menu disables Cut/Paste/Highlight in _popup when widget is disabled/readonly
  _start_mic declines loudly via _qlog + set_status when target is not writable

Room Flow & Optional Visible Matrix Timer:
  tabbar order: Session setup | ☸ Wheel of Life | 🎯 Goals | 📋 Planning | 💰 Treasury | 📊 Track | 📓 Study
  remove "More rooms:" footer and "Treasury follows Ideas." lock
  remove Timer (min) dropdown from Session setup; _begin() no longer starts invisible timer
  add visible optional Focus Timer cluster (preset + MM:SS display + Start/Stop button) on Matrix toolbar
  add open_matrix_room() and open_planner_room() helpers; place 🎯 Matrix & 🗓 Planner at top of 📋 Planning
```
