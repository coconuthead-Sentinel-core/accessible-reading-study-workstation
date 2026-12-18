# Work Order — Batch 2: Piper Voices, Unified Rooms, Hub Cards & Check-In Home (2026-12-18)

- **Branch:** `antigravity/qa-batch2-rooms-voices-2026-12-18` (branched from `antigravity/qa-first-screen-batch-2026-12-18` `82f5b64`)
- **Owner authorization:** Authorized 2026-12-18 after live QA walk of Batch 1 (`qa_walk_2026-12-18.md`, items `Q24`–`Q31`).

## Scope Statement

Fix every defect and approved design change logged in Round 2 (`Q24`–`Q31`):
1. **Q24 (Piper neural voices silent highlight crash):** Pin `lyceum/tts_voices.py` to HuggingFace `v1.0.0` (single-codepoint JSON configs compatible with `piper.exe 2023.11.14-2`), add pure `voice_config_compatible(config)` validation, upgrade `scripts/install_tts.ps1` to auto-repair incompatible 1.5.0 configs on disk, capture Piper stderr in `_ftb_read_toggle` and `read_aloud`, and fall back loudly to Windows SAPI instead of silently highlighting when Piper fails. Repair live install voices and verify WAV output on both Amy and Ryan.
2. **Q25 (`City Gates` slider thumb visibility):** Give all 8 `tk.Scale` thumbs clear contrast and grab size against the dark trough.
3. **Q26 (Approved 7-tab Sentinel naming & brand-scrub):** Rename the top room tabs to `Check-In | 🏰 City Gates | 🎯 Goals | 📋 Plan | 💰 Treasury | 📊 Track | 📓 Study` with warm, brand-free room headings and plain-English subtitles across Check-In, City Gates, Plan, Treasury, Track, and Study.
4. **Q27 (Stuck nudge flashers):** Unify `_flash_ideas_button`, `_flash_ten_goals_button`, `_flash_vision_button`, and `_flash_review_button` onto one `_pulse_button` helper that records each button's true base background (`_base_bg`) and restores it cleanly when pulsing finishes.
5. **Q28 (Single door to Priority Table & Weekly Schedule; remove `Begin Session ▶`):** Remove the green `Begin Session ▶` button from `Check-In` (auto-starting the sitting when primary task or notes are edited so `⏹ End session` remains automatic). Remove `Matrix` and `Planner` tabs from `Study`, moving them to dedicated dockable windows opened from `📋 Plan` (`open_matrix_room`, `open_planner_room`). Auto-front today's primary task when opening `Priority Table`.
6. **Q29–Q30 (Fix `Treasury` frozen width & unify `Plan`, `Treasury`, `Track` hubs):** Replace Treasury's fixed-width canvas with responsive `_session_scroll_form`, and build all three hub windows with one shared responsive card layout (bordered `BG_PANEL` cards, icons, readable 10 pt text with `<Configure>` wrap reflow, mousewheel scrolling, and `<Escape>` close).
7. **Q31 (`Check-In`-only home board):** Move the 7-tab room bar directly beneath the floating toolbar (status bar pinned cleanly at the bottom of `root`), and move **Your Purpose** + **Daily Actions (Scoreboard)** + Tip inside Tab 1 (`Check-In`) only so `City Gates` and `Goals` own 100% of the viewport below the tabs.

## Out of Scope

- No changes to the five-group floating toolbar (`e35b5bb`).
- No SQLite schema changes or live `study.db` edits.
- No marketing landing page, Stripe integration, or companion gamification additions (parked for post-QA).

## The Four Lines

- **What breaks right now:** Piper Amy & Ryan voices crash silently (`"aɪ" is not a single codepoint`) while Read highlights with no sound; City Gates sliders vanish into the dark track; Plan and Track tabs get stuck pink/purple after nudges; Matrix has 3 duplicate doors and clogs the Study bar; Treasury leaves ~60% of maximized screens blank; and Purpose + Scoreboard push City Gates and Goals half off-screen.
- **What changes:** Pin compatible `v1.0.0` Piper voice configs + runtime stderr/fallback guard; build shared `_pulse_button` and hub-card helpers; move Matrix & Planner into dedicated Plan windows and drop `Begin Session ▶`; apply the owner-approved 7-tab Sentinel naming; and move Purpose + Scoreboard inside `Check-In` only.
- **How we prove it:** Pure kernel tests (`tests/test_tts_voices.py`, `tests/test_session_front.py`), Batch 2 real-Tk regression tests (`tests/test_qa_batch2_2026_12_18.py`), full `scripts/ci_test_gate.py` (`0` failures, `0` errors, `0` skips), live `piper.exe` WAV verification on Amy + Ryan, and live `PrintWindow` visual screenshots.
- **What stays untouched:** Five-group floating toolbar, SQLite tables/data, Goals/Treasury calculator math, and `origin/main` (pushed to `antigravity/` branch).

## Pseudocode (Stage 2)

```text
# 1. Pure kernels
lyceum/tts_voices.py:
  _HUB = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0"
  voice_config_compatible(config_dict):
    inspect config_dict["phoneme_id_map"] keys
    if any key has len(key) != 1:
      return (False, "incompatible multi-codepoint phoneme key(s): ...")
    return (True, "")

lyceum/session_front.py:
  NAV_TAB_LABELS = ("Check-In", "🏰 City Gates", "🎯 Goals", "📋 Plan", "💰 Treasury", "📊 Track", "📓 Study")
  ensure_session_started(state, now_iso, today_iso, primary, notes):
    if (primary or notes) and not session_needs_handoff(state):
      set session_start_iso = now_iso, session_start_date = today_iso, drop session_end_iso
    return updated state

# 2. Shell + installer
scripts/install_tts.ps1:
  for each voice: if .onnx.json fails voice_config_compatible, re-download both .onnx and .onnx.json

sentinel_personal_development.py:
  _ftb_read_toggle / read_aloud (Piper path):
    capture stderr; if returncode != 0 or wav_size <= 44:
      log _qlog/_vlog, announce warning in status, fall back to SAPI for speech (never silent highlight)
  _pulse_button(btn, pulse_color, times=6):
    stash btn._base_bg once; alternate pulse_color / _base_bg; restore _base_bg + _ink(_base_bg) at n==0
  _build_hub_card(grid, r, c, label, cmd, color, desc):
    BG_PANEL frame + #334155 border + full-width button + 10pt FG_TEXT label with <Configure> wrap reflow
  open_planning_hub / open_money_panel / open_track_hub:
    all use _session_scroll_form (responsive width) + _build_hub_card + <MouseWheel> + <Escape>
  open_matrix_room / open_planner_room:
    dedicated dockable Toplevels with room signs, auto-front primary task on Matrix open, Focus timer + End session bar
  open_study_workspace:
    remove ("matrix", ...) and ("planner", ...) from Study tabs
  __init__ & _build_session_start_panel:
    self.status packed side=BOTTOM on root
    ss_inline packed at TOP of dash (7-tab room bar immediately under Floating Toolbar)
    Purpose banner + Scoreboard + Tip packed INSIDE Tab 1 ("Check-In") only
    remove Begin Session button; Check-In save auto-calls ensure_session_started()
    City Gates tk.Scale thumbs styled clearly visible; "(Ziglar's Wheel of Life.)" scrubbed
```
