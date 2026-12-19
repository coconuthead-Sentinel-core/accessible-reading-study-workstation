# Work Order — Batch 5: Upgrade US Male Voices (`Q37`), Matched `End`/`Minimize` Controls (`Q38`), & Unified Bookend Bar Symmetry (`Q39`–`Q40`)

- **Date:** 2026-12-19
- **Branch:** `antigravity/qa-batch5-voices-bar-symmetry-2026-12-19` (branched from `0795571`)
- **Owner authorization:** Explicit Rule-of-Three agreement and "put this in your do-now quadrant" go-ahead for Option A (`Q37`), aligned `⏹ End` + `— Minimize` on both Study and Main bars (`Q38`), and symmetrical `🤖 AI Chat` left-anchor + ordered Study bar (`Q39`–`Q40`).
- **Scope:** Strictly `Q37`, `Q38`, `Q39`, `Q40`, plus updating `Sentinel-Fix-Log.md` and `FOREMAN_LOG_2026-12-19.md`.

---

## Pseudocode

### 1. Five Rock-Solid Offline Voices & Retired Faulty Model Cleanup (`Q37`, `lyceum/tts_voices.py`, `lyceum/text_norm.py`, `scripts/install_tts.ps1`)
```text
# lyceum/tts_voices.py
FEMALE_VOICE    = "en_US-amy-medium"     -> "Amy (US Female)"
MALE_VOICE      = "en_US-ryan-high"      -> "Ryan (US Male)"    # replaces unstable en_US-ryan-medium
US_MALE_VOICE_2 = "en_US-joe-medium"     -> "Joe (US Male)"
UK_FEMALE_VOICE = "en_GB-cori-medium"    -> "Cori (UK Female)"
UK_MALE_VOICE   = "en_GB-alan-medium"    -> "Alan (UK Male)"

DEFAULT_VOICES  = (FEMALE_VOICE, MALE_VOICE, US_MALE_VOICE_2, UK_FEMALE_VOICE, UK_MALE_VOICE)
RETIRED_VOICES  = ("en_US-ryan-medium",)   # unstable v1.0.0 duration predictor (collapses to ~5 w/s)

function sort_voice_filenames(filenames):
    retired_files = {vid + ".onnx" for vid in RETIRED_VOICES}
    keep only *.onnx not in retired_files
    sort with DEFAULT_VOICES order first, then extras alphabetically

# scripts/install_tts.ps1
after reading manifest from lyceum.tts_voices:
    remove any retired voice .onnx / .onnx.json files present in tts\voices
    install/verify all 5 DEFAULT_VOICES from HuggingFace resolve/v1.0.0

# lyceum/text_norm.py (_normalize_code_span)
strip _NON_SPEECH_SYMBOLS (emojis/pictographs like 🐢, 🐇) inside backtick code spans too
so espeak-ng never reads emoji names from `🐢 Slowest` or `🐇 Faster`
```

### 2. Matched `⏹ End` + `— Minimize` Controls & Symmetrical Bar Order (`Q38`–`Q40`, `lyceum/session_front.py`, `sentinel_personal_development.py`)
```text
# Shared window-control geometry constants on BOTH bars:
END_LABEL = "⏹ End"
MIN_LABEL = "— Minimize"
CTRL_WIDTH = 10, FONT = ("Segoe UI", 9, "bold"), PADX = 6, PADY = 5, BORDERWIDTH = 0

# Main Dashboard room bar (_build_session_start_panel):
Left-to-right room tabs:
  [🤖 AI Chat] [Check-In (active)] [🏰 City Gates] [🎯 Goals] [📋 Plan] [💰 Treasury] [📊 Track] [📓 Study]
Right-aligned window controls (inline mode, packed BEFORE room flow starvation):
  [⏹ End (shown only while sitting is active)] [— Minimize]
Inline bottom btn_row removed (Chat and End now live consistently on the top bar).

# Study Workspace bar (open_study_workspace):
Top container frame `study_top`:
  Right side `study_ctrl` (packed side=RIGHT first so never starved):
    [⏹ End (shown only while sitting is active)] [— Minimize]   # EXACT same width & height!
  Left side `tabbar` (_FlowFrame, fill=BOTH, expand=True):
    Companion:   [🤖 AI Chat]
    Study/Notes: [📝 Study Notes (active on open)] [📅 Journal] [📌 Topics] [📒 Glossary]
                 [📑 Commentary] [🗂 Card Grid] [🧠 Review]
    Library:     [📂 Open] [📚 Library] [🗒 Prompts]
Below top bar: slim 1-line `🎯 Active sitting: <task>` caption bar (shown while sitting is active, no misaligned button).
```

---

## Verification Plan
1. Unit tests in `tests/test_tts_voices.py`, `tests/test_text_norm.py`, `tests/test_session_front.py`.
2. Re-point affected navigation assertions in `tests/test_goals_one_door.py` and `tests/test_qa_batch_2026_12_18.py`.
3. Add real-Tk layout measurement tests in `tests/test_qa_batch5_2026_12_19.py` proving:
   - On **BOTH** Main Dashboard and Study Workspace: `🤖 AI Chat` is slot #1 on the left; `Check-In` / `Study Notes` open active at slot #2; `⏹ End` sits immediately left of `— Minimize` on the **exact same `winfo_y()`**, with **exact same `winfo_width()`** and **exact same `winfo_height()`**!
   - Retired `en_US-ryan-medium.onnx` is filtered out by `sort_voice_filenames()`.
   - Backtick emojis (`🐢 Slowest`, `🐇 Faster`) are stripped for speech.
4. Capture & visually inspect `PrintWindow` screenshots of **Main Dashboard** and **Study Workspace** (with active sitting ON) to verify pixel-perfect symmetry.
5. Run full `scripts/ci_test_gate.py` (`0` failures, `0` errors, `0` skipped), commit, push to GitHub, sync live OneDrive install, copy verified `en_US-ryan-high` + `en_US-joe-medium` into live `tts\voices\` and run `scripts/install_tts.ps1` (confirming retired `en_US-ryan-medium` is removed), and live-verify **ALL 5 VOICES** (`Amy`, `Ryan`, `Joe`, `Cori`, `Alan`) on the exact failing Batch 4 sentence!
