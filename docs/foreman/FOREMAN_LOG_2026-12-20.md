# Shop Foreman Handoff Log — 2026-12-20

**Active Project:** Sentinel Forge — Personal Development (sole active project per 2026-12-15 owner decision)
**Outgoing Foreman:** Falcon (Antigravity)
**Purpose:** Single-page shift handoff so any coding assistant (Antigravity, Claude, Codex, ChatGPT, Grok) stepping into the Shop Foreman role has the exact branch state, High-DPI root-cause findings, verified CI gate proof, and next QA checklist in 30 seconds.

---

## 1. Current Verified Baseline

- **Latest branch & stack:** `antigravity/qa-batch14-ai-chat-local-specialist-2026-12-21` (built over Batch 14 blueprint `3a8bb22` → Batch 13 `d7f6cf3` [Owner UAT ✅ 2026-12-21] / blueprint `9b9f3fa` → Batch 12 `f4adb5a` / blueprint `9d1019d` → Batch 11 `f2ae294` [Owner UAT ✅ 2026-12-20, 8/8 screens] / blueprint `d65e6da` → Batch 10 `e5b601f` [Owner UAT ✅ 2026-12-20] / blueprint `9c19947` → Batch 9 `ac958f6` / blueprint `335a8f1` → Batch 8 `6c90003` [Owner UAT ✅ 2026-12-20] → Batch 7 `b827199` → Batch 6 `b6e2e76` / blueprint `e682c95` → Batch 5 `8ecd431` → Batch 4 `0795571` → Batch 3 `4f413a0` → Batch 2 `1143bf9` → Batch 1 `82f5b64` → Toolbar `e35b5bb`).
- **Station sync:** `%USERPROFILE%\OneDrive\Sentinel personal development` (live install) and `%USERPROFILE%\Desktop\Sentinel personal Development` synced to `antigravity/qa-batch14-ai-chat-local-specialist-2026-12-21`, with all **5 verified offline Piper `v1.0.0` voices** installed under `tts\voices\` (`Amy`, `Ryan high`, `Joe`, `Cori`, `Alan`).
- **CI Test Gate (mandatory runner — never trust bare `pytest` or raw skip counts):**
  - `%LOCALAPPDATA%\Programs\Python\Python313\python.exe scripts/ci_test_gate.py`
  - **Latest verified gate:** **`ran 1451 | failures 0 | errors 0 | skipped 0`** (`358.81 s`, isolated `$env:USERPROFILE`).
- **Preserved branches (DO NOT DELETE):**
  - `antigravity/reader-sash-lifecycle` (`9110a1a`)
  - `codex/grok-build-goal-carry-feedback` (`eed9af5`)

---

## 2. Batch 8 Root-Cause Record (`Q47`–`Q48`, Windows 175% High-DPI)

*Full ≤4-sentence proofs and reusable pseudocode live in [Sentinel-Fix-Log.md](../wiki/Sentinel-Fix-Log.md); work order in [QA-BATCH-2026-12-20-batch8-dpi-toolbar-focus.md](../work-orders/QA-BATCH-2026-12-20-batch8-dpi-toolbar-focus.md).*

| ID | Defect (Owner Live UAT) | Verified Root Cause | Permanent Fix & Guard |
| --- | --- | --- | --- |
| **Q47** | Row-1 dropdown pills (`Quality`, `Scope`, `Highlight`, `Voice`) squashed to `~6 px` tall and `Highlight` sliced to `H`; undocked floating toolbar stretched to `757 px` tall at 175% DPI | `_FlowFrame.finalize()` measured 5-layer nested `OptionMenu` pickers before idle propagation finished and `_reflow()` only re-ran on `total_h` changes (locking stale `place(270, 78)`); undocking mapped `Toplevel` at `200 px` wide before `_ftb_size_to_contents()` | Flush `update_idletasks()` before measuring in `finalize()`, detect any child `(w, h)` change via `items_signature()` with bounded `after_idle` + `<Map>` settle checks, call `finalize()` synchronously when docked, and withdraw the floating `Toplevel` until sized (`1452 × 233`). Guarded in `tests/test_toolbar_groups.py` + `tests/test_toolbar_layout.py`. |
| **Q48** | Row-2 `Focus` card chopped Line 1 and sliced Line 2 horizontally in half at 175% High-DPI | Hardcoded `width=308, height=38` with `pack_propagate(False)` while `Segoe UI 10 bold` requires `31 px/line` (`62 px` for 2 lines) under `enable_high_dpi_awareness()` | Replaced fixed pixels with live font-metric `focus_box_geometry(linespace, char_width, lines=2, chars_per_line=43)` (`602 × 70 px` at 175% DPI, `344 × 42 px` at 100% DPI) and pixel-aware 2-line wrapping `fit_focus_lines()`. **Owner UAT ✅ 2026-12-20** (7/7 Study screens green). |
| **Q49** | Library window had upside-down bottom bar, dead empty `lib_tools` top strip, scrambled Study tab order (missing `Card Grid`), mixed button heights without wrap, and no right-hand `— Minimize` | Legacy bottom `btn_row` pre-dated Study's unified Choice A top bar (`_FlowFrame` + matched bookends) | Shared `STUDY_DARK_TABS` + `LIBRARY_TOOLS` in `lyceum/session_front.py`; rebuilt `open_library()` with one unified `_FlowFrame` top bar (7 dark Study tabs → Library tools → `— Minimize`), removed dead strip & bottom bar, added live reflow in `_ambience_sync_button()`. Nano Banana blueprint `335a8f1`. |
| **Q50** | `📂 Open` on Study and `➕ Add files…` on Library duplicated the floating toolbar's universal `🟢 Add` lamp | Redundant add buttons across Study and Library diluted the floating toolbar traffic light (`🟢 Add · 🟡 Save · 🔴 Delete`) as the single go-to safe place | Retired `📂 Open` from Study (`10` clean buttons) and `➕ Add files…` from Library (`9` clean buttons), wired `_library_search_entry` focus + `_ftb_last_focus_target` on open and re-lift. **Owner UAT ✅ 2026-12-20**. |
| **Q51** | Library top bar carried `[— Minimize]` alone without `[⏹ End]` beside it | Library was the only primary window missing the matched `[⏹ End]` right-hand bookend shared by Main Dashboard and Study Workspace | Added `SESSION_END_BUTTON_ATTRS` in `lyceum/session_front.py`, wired matched `_library_session_end_btn` directly left of `_library_min_btn` in `open_library()`, and synced all 3 windows in lockstep via `_refresh_session_end_button()`. **Owner UAT ✅ 2026-12-20** (8/8 screens green). |
| **Q52** | Prompt Library carried 3 legacy bottom buttons (`➕ Add`, `+ New`, `📋 Paste → Response`) fighting the docked Traffic Light while `🟡 Save` refused brand-new prompts | Prompt Library's Traffic Light was wired backward relative to Study Notes & Journal and kept legacy inline buttons | Added pure decision kernel (`missing_prompt_fields`, `classify_prompt_add`, `classify_prompt_save`) in `lyceum/prompt_archive.py`, removed all 3 bottom buttons & dead paste helper, aligned `🟢 Add` / `🟡 Save` / `🔴 Delete` with Study Notes & Journal, kept right-click Paste + `Ctrl+V`, and wired focus + `_ftb_last_focus_target` on open/re-lift. Nano Banana blueprint `9d1019d`; guarded by headless + real-Tk tests (`1,432` passing, `0` skipped) + live High-DPI capture. |
| **Q53** | `Memory Review` used unexplained Anki jargon (`1 Again / 2 Hard / 3 Good / 4 Easy`), had no docked Floating Toolbar (`▶ Read`, `A−/A+`, `🔴 Delete`), no way to retire stale cards, and wiped comeback feedback immediately | `open_srs_review()` used static `tk.Label`s outside toolbar docking, never wired `suspend_card()` or Glossary deletion sync, and cleared `feedback_var` inside `_next_card()` | Added pure timing/formatting/preview/retirement helpers in `lyceum/srs.py`, docked Floating Toolbar to `"srs_review"`, switched card surface to read-only `tk.Text` for `▶ Read` + `A−/A+` + `Format`, replaced Anki labels with plain-English companion timers (`1 Still learning` · `2 Tough` · `3 Got it!` · `4 Know it cold`) + 1-line helper, preserved feedback banner across `_next_card(clear_feedback=False)`, wired `🔴 Delete` safe retire, and synced Glossary deletions. **Owner UAT ✅ 2026-12-21**. |
| **Q54** | AI Chat silently flooded `llama3.2:3b`'s `2048`-token window with 6 unbounded buckets, sent 0 prior turns (amnesia), pushed cloud-AI `Prompt Coach` clutter, lacked `A−/A+` / `OpenDyslexic`, and startled with auto-read | `_build_tab_ai_chat()` dumped Library/OneDrive/Attach/Cards/Web with no combined budget, `ai_brain.ask()` took no history, and chat widgets weren't enrolled in `_apply_study_legibility()` | Added `lyceum/chat_specialist.py` (`assemble_local_turn`, `trim_to_token_budget`, `apply_quick_job`, `budget_meter_state`) and backwards-compatible multi-turn `history` in `ai_brain.py`; rebuilt AI Chat with explicit single-focus `Look in:` picker, 4 Small-Model Quick Jobs, live word-budget meter, 2-turn memory reset on Clear Chat, opt-in `🔊 Auto-Read` (default off), and live `A−/A+` & `Format` legibility. Blueprint `3a8bb22`; guarded by `1,451` passing (`0` skipped) + live High-DPI capture. |

### Standing High-DPI Shop Lesson (Carry Forward)
1. **`enable_high_dpi_awareness()` runs in `main()` before `tk.Tk()`**, so real owner runs operate at `1920 × 1080` physical pixels (`tk scaling ≈ 2.336`, ~1.75× font metrics), whereas bare test scripts default to `96 DPI`.
2. **Never hardcode pixel widths or heights under `pack_propagate(False)`** for text containers — always compute from `tkfont.Font.metrics("linespace")` and `font.measure("n")`.
3. **In shared-root real-Tk suites (`gui_base._shared_root()`):** changing `tk scaling` mid-process updates newly created `tkfont.Font` instances while tuple fonts (`("Segoe UI", 9)`) keep the cached scaling from the first test that referenced them; measure `OptionMenu` shells against each `om.winfo_reqheight()` so the gate stays strict without cross-test cache flake.

---

## 3. Next Live Owner QA Checks (After Restarting App)

1. **Batch 14 AI Chat — Calm Local Specialist (`Q54` · Path 1):** Open **`🤖 AI Chat`** and confirm:
   - Cluttered cloud-AI buttons (`Web search`, `OneDrive`, `Draft`, `Improve / Prompt quality`) are gone.
   - All 4 Small-Model Quick Jobs (`🧹 Tidy text`, `✂ Key points`, `🏷 Title note`, `🗂 Find card`), single-focus **`Look in:`** picker, **`📎 Attach`**, live word-budget meter (`X / ~1,074 words`), and **`🔊 Auto-Read`** (default off) sit cleanly above the input box.
   - Follow-up questions remember the last 2 exchanges (and **`🧹 Clear Chat`** resets memory cleanly).
   - **`A− / A+`** and **`OpenDyslexic`** resize BOTH the chat history and input box live!
2. **Batch 12 Prompt Library Pure Traffic Light (`Q52` Option A):** Open **`🗒 Prompts`** and confirm all 3 bottom buttons are gone and **`🟢 Add` / `🟡 Save` / `🔴 Delete`** match Study Notes & Journal.
3. **Optional next roadmap items (awaiting owner nod):**
   - **Path 2 (Cloud Companion / BYOK API Key Switch):** Optional `Local Offline` ↔ `Cloud API Key` toggle inside AI Chat when ready.
   - Library's Windows `vista` ttk Treeview headers (`Book Name` / `# Chapter` / `Page`) dark-slate contrast polish.
4. **Remaining rooms to QA walk (when ready):** **🏰 City Gates**, **🎯 Goals**, **📋 Plan**, **💰 Treasury**, **📊 Track**.
