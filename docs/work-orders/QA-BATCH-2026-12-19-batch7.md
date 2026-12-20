# Work Order — Batch 7 (`Q42`–`Q46`): Speech Comma/Cross Fix, Study Notes Green Add, Format Pill Breathing Room, `Toolbar` & `Focus` Row-2 Cards

- **Date:** Saturday, December 19, 2026
- **Branch:** `antigravity/qa-batch7-toolbar-focus-notes-2026-12-19` (branched from `b6e2e76`)
- **Owner Authorization:** Explicit Rule-of-Three agreement and `go` to build Batch 7 (`Q42`, `Q43` Option A, `Q44`, `Q45` Style 1, `Q46` Focus card).
- **Scope:** Strictly `Q42`–`Q46`, regression tests, live `PrintWindow` verification, permanent logs, full `scripts/ci_test_gate.py`, GitHub push, and live OneDrive install sync.

---

## Pseudocode (Written Before Code)

### 1. `Q42` — Preserve Commas Between Backtick Spans & Speak `75×30` as `75 by 30` (`lyceum/text_norm.py`)
```text
regex _DIM_CROSS = r"(\d[\d,]*(?:\.\d+)?)\s*×\s*(\d[\d,]*(?:\.\d+)?)"

function _normalize_code_span(code):
    strip _NON_SPEECH_SYMBOLS
    replace _DIM_CROSS -> "\1 by \2"
    expand "_" -> " underscore ", "/" -> " slash "
    collapse duplicate spaces and strip

function _strip_markdown_and_symbols(prose):
    ...existing link/markdown/emoji/range rules...
    replace _DIM_CROSS -> "\1 by \2"
    DO NOT run line-start stray-comma strip inside isolated segments between backticks!

function normalize_for_speech(text):
    split on atomic `code spans` and normalize each segment
    joined = "".join(out)
    # Run stray line-leading comma cleanup ONCE on real lines AFTER rejoining:
    joined = re.sub(r"(?m)^[ \t]*,[ \t]+", "", joined)
    clean duplicate horizontal spaces per line and return
```

### 2. `Q43` — Wire 🟢 Add Directly to Study Notes & Drop Leftover Grey `+ New` (`sentinel_personal_development.py`)
```text
in _study_add_from_toolbar():
    if not self._study_workspace_visible():
        return False
    tab = self._study_active_tab
    if tab == "study_notes":
        if editor has non-empty body or non-stamp title:
            self._save_study_notes()     # never lose unsaved words
        self._new_study_note()           # fresh date-stamped note
        self.set_status("📝 Ready for a new study note.")
        return True
    ...existing grid / topics / glossary / commentary branches...

in _build_tab_study_notes():
    remove the leftover grey "＋ New" button from the header
    (Add, Save, and Delete now all live consistently on the floating toolbar)
```

### 3. `Q44` — Airy `Format` Dropdown Pill for `OpenDyslexic` (`sentinel_personal_development.py`)
```text
in _build_floating_toolbar_widgets():
    _fmt_w = max(13, _labels.widest_display(_pnames()) + 1)
    build Format picker with width=_fmt_w   # up from hardcoded 11 so 'OpenDyslexic' has breathing room
```

### 4. `Q45` + `Q46` — `Toolbar` & `Focus` Matching Rounded Cards on Row 2 (`lyceum/toolbar_layout.py`, `sentinel_personal_development.py`)
```text
# lyceum/toolbar_layout.py
TOOLBAR_GROUPS = (
    Tier 0 (Row 1): Dictate, Read, Voice
    Tier 1 (Row 2): Text, Actions, Toolbar ("Tour", "Undock"), Focus ("Focus",)
)

function format_focus_banner(task, active, max_chars=96):
    if not active:
        return "🎯 No active sitting — name your focus in Check-In"
    clean = collapse_whitespace(task)
    if not clean:
        return "🎯 Active sitting in progress"
    text = "🎯 " + clean
    if len(text) > max_chars:
        truncate cleanly at word boundary + "…"
    return text

# sentinel_personal_development.py
in _build_floating_toolbar_widgets(parent):
    remove old right-side shell_rail & _ftb_right_divider (frees ~115 px on Row 1!)
    build Group 6 "Toolbar" (_ftb_group(body, "Toolbar"), tier=1):
        side-by-side _PillButton("❓ Tour", min_width=76) + _PillButton(dock_text, min_width=86)
    build Group 7 "Focus" (_ftb_group(body, "Focus"), tier=1):
        fixed inner container (width=310, height=38, pack_propagate=False) so Focus matches
        Row-2 card height (~62 px) and never shifts toolbar geometry or scales with A-/A+:
        tk.Label(textvariable=self._ftb_focus_var, font=("Segoe UI", 10, "bold"),
                 wraplength=302, justify=LEFT, anchor="w")
    seed Focus text from current handoff state cleanly

in open_study_workspace():
    remove the separate slim study_session_bar strip below Study tabs (reclaims ~28 px height;
    active sitting focus now rides everywhere inside the floating toolbar's Focus card)

in _refresh_session_end_button(state):
    update self._ftb_focus_var text via toolbar_layout.format_focus_banner(task, needs)
    and foreground color (FG_TEXT when active, FG_MUTED when idle)
```

---

## Verification Plan
1. Headless unit tests in `tests/test_text_norm.py` and `tests/test_toolbar_layout.py` green BEFORE UI wiring.
2. Re-point toolbar schematic assertions in `tests/test_toolbar_groups.py`, `tests/test_qa_batch4_2026_12_19.py`, `tests/test_qa_batch_2026_12_18.py`, and `tests/test_qa_batch5_2026_12_19.py`.
3. Add dedicated real-Tk regression tests in `tests/test_qa_batch7_2026_12_19.py` proving `Q42`–`Q46`:
   - `Q42`: backtick filename lists keep `, ` and `75×30` reads `"by"`.
   - `Q43`: clicking **🟢 Add** in Study Notes auto-saves the current note, opens a fresh stamped note, and no leftover grey `＋ New` button exists in Study Notes.
   - `Q44`: `Format` dropdown pill width clears `OpenDyslexic` text pixel width with breathing room.
   - `Q45` + `Q46`: At `1097 px`, Row 1 is `[Dictate, Read, Voice]` and Row 2 is `[Text, Actions, Toolbar, Focus]` with equalized row heights, `❓ Tour` + `⇱ Undock` side-by-side inside `Toolbar`, `Focus` stays steady `10 pt` bold even when `A+` scales notes up, updates live on sitting start/end, and Study has no duplicate banner strip.
4. Visually inspect live `PrintWindow` screenshots of **Main Dashboard** (`1097 px` with active sitting) and **Study Workspace** (`1087 px` with docked toolbar + active sitting).
5. Update `Sentinel-Fix-Log.md`, `FOREMAN_LOG_2026-12-19.md`, `Shop-Punch-List.md`, `CHANGELOG.md`, `Engineering-Index.md`, run full `scripts/ci_test_gate.py` (`0` skips), commit, push to GitHub, and sync live OneDrive install.
