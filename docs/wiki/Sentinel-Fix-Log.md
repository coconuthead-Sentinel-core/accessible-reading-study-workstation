# Sentinel Personal Development — Running Fix Log (Pseudocode & Short Proofs)

Permanent GitHub-tracked log strictly for **Sentinel Forge — Personal Development**, governed by [.claude/skills/sentinel-fix-log/SKILL.md](../../.claude/skills/sentinel-fix-log/SKILL.md).

**How any coding assistant uses this file:**
1. Search here first whenever you see a bug in Sentinel Personal Development — if the same bug class was already solved, the exact root cause and reusable pseudocode are right here.
2. Whenever you fix a bug, write your **pseudocode first**, verify the fix through `scripts/ci_test_gate.py` (`0` skips), then append a permanent entry here with a **short proof (at most 4 sentences, one paragraph)** plus its **pseudocode** and push it to GitHub.

---

## Hand-Built Test Shell Missing an `__init__` Attribute (2026-12-24)
- **Area:** `tests/test_reader_sash_lifecycle.py` · **Punch:** 32 · **Guard:** the failing test itself
- **Proof:** `open_study_workspace()` raised `AttributeError: 'BookReader' object has no attribute '_refresh_dash_scroll'`, which looks like an app crash and is not one — an AST walk of the class shows `self._refresh_dash_scroll = …` is a **top-level statement in `__init__`** at `:1480` with no `try` and no `if`, so a real `BookReader()` always has it, while the test builds its subject with `BookReader.__new__(BookReader)` and hand-sets 22 attributes. The fix is one stub in the shell beside the `set_status` stub already there for the same reason. **The tempting fix — a no-op `_refresh_dash_scroll` on the class — was rejected and must stay rejected: it converts a loud `AttributeError` into a silent non-refresh for every future caller, which trades a crash for the invisible-state defect class this shop has ten marks against.** The lasting lesson is the diagnostic one: two of the four call sites guard with `getattr`, and that dead defensiveness is what made a test-harness gap read as a production bug, because code that defends against a condition asserts the condition is reachable.
- **Pseudocode:**
  ```text
  # Diagnosing "object has no attribute X" before writing any fix:
  locate the binding of X
  if binding is a TOP-LEVEL statement of __init__:
      every real instance has X
      -> the caller did not run __init__  (a __new__ test shell, a mock)
      -> FIX THE CALLER. Give the shell the attribute.
  else if binding is inside a try / if / a builder that may not run:
      a real instance may genuinely lack X
      -> FIX THE PRODUCTION PATH: establish the attribute before use,
         or make the dependency explicit.
  NEVER give the class a silent no-op default to make the error go away:
      a crash tells you the order is wrong; a no-op lets the wrong order
      ship and show nothing.  Loud beats silent, always.
  ```

## Clean-IP Static Gate — §2.5 Banned Terms in Shipped Strings (2026-12-24)
- **Area:** `lyceum/ip_terms.py` (new pure core), `sentinel_personal_development.py` · **Commit:** `36e9edd` · **Guard:** `tests/test_ip_terms_gate.py` (12 tests) · **Punch:** 30
- **Proof:** Batch 16 scrubbed the 4DX *lead/lag measure* wording from `lyceum/first_screen.py`, shipped, and left three of the same strings standing in the main file at `:13285`, `:13431` and `:33134`, because the sweep was hand-applied and ended without the static gate its own red-plum law requires. The gate was deliberately run **red** against those three before they were touched — `Lead Measure: 3 shipped, 0 ticketed` — proving it bites, then they were reworded to Batch 16's own approved plain English (*daily actions*) with the `⚙ Edit leads` button renamed `⚙ Edit actions` so the empty-state text and the button it names cannot disagree. The scan is an **AST walk, not a regex**: a regex cannot distinguish a string from a comment and matched the colour literal `"#0d9488"` as one, and the hand count it produced said 22 when the real number was 31 — the nine it missed were six `PAW`/`UAW` strings, a third 4DX string, and two Dream Bucket lines. The remaining 28 are the `💰 Treasury` surface queued to Batch 17 and are held as a **ratchet** — a per-`(file, term)` count that fails the build if it rises *or* if it falls without being lowered — because a plain allowlist would admit a new `Latte Factor` beside the twenty already pardoned.
- **Pseudocode:**
  ```text
  # PURE CORE -- lyceum/ip_terms.py, zero Tk, zero I/O
  function scan_source(text, filename) -> violations:
      tree = PARSE text              # ask the parser; never guess with a regex
      for node in tree:
          shipped = []
          if node is CALL <any>.title(...)        -> shipped += string args
          if node is CALL showinfo/showwarning/...-> shipped += string args
          if node is CALL Door(key, NAME, grp, OPENS)
                                                  -> shipped += args 1 and 3
                                                  #  arg 0 is treasury_doors.door,
                                                  #  a PRIMARY KEY: renaming it is
                                                  #  a migration, not an IP fix
          if node has KEYWORD text/title/label/message -> shipped += value
          for s in shipped:          # f-strings: walk their literal parts
              for term in BANNED_TERMS:
                  if matches(term, s): yield Violation(file, line, term, s)

  function matches(term, s):
      if term is a SHORT ALL-CAPS acronym:   # PAW, UAW
          return case-SENSITIVE whole-word hit    # else "spawn" and "paws" fire
      return case-insensitive hit anchored at a word START
                                              # suffix allowed: "Dream Buckets"
                                              #   is the same mark wearing an s

  # GATE -- tests/test_ip_terms_gate.py
  actual = tally(scan every shipped source)
  for each (file, term):
      allowed = ALLOWED_DEBT[(file, term)] or 0
      if actual > allowed: FAIL "new banned term shipped"
      if actual < allowed: FAIL "debt paid -- lower the ratchet in this commit"
  POSITIVE CONTROLS: a synthetic violating snippet MUST be caught,
      and a comment, an identifier and a stored Door key MUST NOT be.
  ```

## Toolbar Schematic — Five-Group Rounded Floating Toolbar & Undock Layout (2026-12-18)
- **Area:** `lyceum/toolbar_layout.py`, `sentinel_personal_development.py` · **Commit:** `e35b5bb` · **Guard:** `tests/test_toolbar_groups.py`
- **Proof:** The floating toolbar previously rendered plain titles over an ungrouped strip and clipped controls when undocked because wrapping geometry lived inline and finalized lazily. Extracting a pure whole-group wrapping kernel into `lyceum/toolbar_layout.py` guarantees two rows at `1097 px` and three rows at `760 px` without ever splitting a group. Rendering crisp rounded borders, bottom-centered group labels, dropdown pills, and glowing beacon buttons aligns the live UI to the approved five-group schematic. Finalizing undocked layout synchronously and clamping to screen bounds was verified by `test_toolbar_groups.py` and owner live UAT.
- **Pseudocode:**
  ```text
  function pack_groups(groups, available_width):
      rows = [[]]
      row_width = 0
      for group in groups:
          if rows[-1] is non-empty and row_width + group.width > available_width:
              rows.append([])
              row_width = 0
          rows[-1].append(group)
          row_width += group.width
      equalize height across every group in each row
      return rows

  on undock:
      rebuild toolbar inside floating Toplevel
      call _reflow() and update_idletasks() synchronously
      clamp window (x, y, w, h) inside visible screen bounds
  ```

---

## Q1–Q23 — First-Screen Contrast, Session End, Real Archive, Mic Guard, & Room Flow (2026-12-18)
- **Area:** `lyceum/session_front.py`, `lyceum/archive_counts.py`, `sentinel_personal_development.py` · **Commit:** `82f5b64` · **Guard:** `tests/test_qa_batch_2026_12_18.py`
- **Proof:** Several first-screen controls failed WCAG contrast because `_ink()` passed `"white"` instead of `"#ffffff"` to `contrast.ink_for()`, while `Session End` froze the toolbar via `grab_set()`, dictation vanished silently when aimed at read-only `Last session`, and `Timer (min): 25` started an invisible background clock. Passing `"#ffffff"` restores crisp dark ink on bright fills, replacing `Session End` with a non-modal 3-box form keeps the toolbar usable, and `is_writable_mic_target()` rejects read-only targets loudly instead of dropping dictated words. Adding an atomic Real Archive viewer (`archived_work` restore/delete) and moving an optional visible Focus Timer onto the Priority Table eliminated hidden state across Screen 1. Verified via `scripts/ci_test_gate.py` (`1,373` passing, `0` skipped) and owner live inspection.
- **Pseudocode:**
  ```text
  function _ink(bg_hex):
      return contrast.ink_for(bg_hex, dark=BG_DARK, light="#ffffff")

  function start_mic(target_widget):
      if not is_writable_mic_target(target_widget.state):
          log breadcrumb + show "read-only" status message
          return   # never record and silently discard words

  function archive_leftover_work(today):
      within ONE atomic SQLite transaction:
          copy open Do Now lines & today's open planner tasks into archived_work
          remove open lines from eisenhower('do') and mark planner rows archived_at
      hide Archive button when leftover count == 0; update View Archive count
  ```

---

## Q24 — Piper Neural Voices Silent Highlight Fix (2026-12-18)
- **Area:** `lyceum/tts_voices.py`, `scripts/install_tts.ps1`, `sentinel_personal_development.py` · **Commit:** `1143bf9` · **Guard:** `tests/test_tts_voices.py`, `tests/test_qa_batch2_2026_12_18.py`
- **Proof:** Selecting Piper Amy or Ryan highlighted text on screen with zero sound because HuggingFace `resolve/main` upgraded configs to Piper `1.5.0` with two-character vowel-cluster keys (`"aɪ"`, `"aʊ"`), which immediately aborted bundled `piper.exe 2023.11.14-2` while `_ftb_read_toggle()` discarded stderr and kept highlighting silently. Pinning `lyceum/tts_voices.py` to `resolve/v1.0.0` and checking every `.onnx.json` with `voice_config_compatible()` in `scripts/install_tts.ps1` automatically replaces incompatible configs with single-codepoint models. Capturing Piper stderr inside `_ftb_read_toggle()`, logging the error, warning in the status bar, and falling back to Windows SAPI ensures a failed neural voice can never fail silently again. Live-verified on `piper.exe` producing valid WAV audio for both Amy and Ryan and confirmed by owner UAT.
- **Pseudocode:**
  ```text
  constant HUB = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0"

  function voice_config_compatible(config):
      if phoneme_id_map is missing or empty: return (False, "missing map")
      bad = [k for k in phoneme_id_map if len(k) != 1]
      if bad: return (False, "incompatible multi-codepoint phonemes: " + sample(bad))
      return (True, "")

  in _ftb_read_toggle():
      run piper.exe with stderr=PIPE
      if returncode != 0 or wav_size <= 44:
          log stderr tail + show status warning
          fall back to Windows SAPI for this chunk
  ```

---

## Q25–Q31 — Check-In-Only Home Board, Visible Sliders, Plan-Owned Matrix/Planner, & Unified Hub Cards (2026-12-18)
- **Area:** `lyceum/session_front.py`, `sentinel_personal_development.py` · **Commit:** `1143bf9` · **Guard:** `tests/test_qa_batch2_2026_12_18.py`
- **Proof:** City Gates slider thumbs blended into the dark track, nudge flashers left `Plan` and `Track` stuck pink or purple, `Treasury` froze at a narrow width leaving 60% blank space on maximize, and Purpose plus Scoreboard consumed the top half of every room. Styling all City Gates scales with raised high-contrast handles (`#cbd5e1`) plus `N / 10` readout badges, routing all four flashers through one `_pulse_button` helper storing `_base_bg`, and rebuilding Plan, Treasury, and Track on one responsive `_session_scroll_form` + `_build_hub_card` grid fixed every visual defect at its root. Removing `Begin Session ▶` (auto-starting sittings via `ensure_session_started()`), moving Priority Table and Weekly Schedule out of Study into Plan windows, and placing Purpose and Scoreboard inside Check-In only gave every room one clear job and full vertical height. Verified by `test_qa_batch2_2026_12_18.py` (`1,386` tests green) and 7 live `PrintWindow` captures.
- **Pseudocode:**
  ```text
  function _pulse_button(btn, pulse_color, times):
      base = getattr(btn, "_base_bg", btn.cget("bg"))
      if times <= 0:
          btn.configure(bg=base, fg=_ink(base))
          return
      toggle between pulse_color and base; schedule next tick with times - 1

  function ensure_session_started(state, now_iso, today_iso, primary, notes):
      save primary and notes into state
      if (primary or notes) and not session_needs_handoff(state):
          set session_start_iso = now_iso, session_start_date = today_iso
          clear session_end_iso
      return state
  ```

---

## Q32–Q33 — Piper "Running Water" Speech Clarity & Curated UK Offline Voices (2026-12-18)
- **Area:** `lyceum/text_norm.py`, `lyceum/reading.py`, `lyceum/tts_voices.py`, `sentinel_personal_development.py` · **Commit:** `4f413a0` · **Guard:** `tests/test_qa_batch3_voices_2026_12_18.py`
- **Proof:** Piper sounded like garbled "running water" on large pasted notes because `normalize_for_speech()` sent raw Markdown stars (`**`), arrows, and emojis straight to `espeak-ng` (gluing `**` onto periods and disabling sentence breaks), and `Entire text` fed 1,000+ phoneme blobs that collapsed `Ryan`'s duration model to `4.85 words/sec`. Stripping Markdown formatting and emojis in prose for speech only (leaving on-screen text untouched) and splitting each chunk via `piper_utterances(max_chars=220)` with `--sentence_silence 0.25` keeps every VITS forward pass inside its clear cadence window. Adding `v1.0.0`-verified `en_GB-cori-medium` and `en_GB-alan-medium` with friendly sorted labels expanded offline voice choice to four natural voices. Live-verified on `piper.exe` (`2.40–2.77 w/s` across all 4 voices) and confirmed by owner live UAT on Cori, Alan, and Amy.
- **Pseudocode:**
  ```text
  function normalize_for_speech(text):
      split on atomic `code spans`
      for prose segments only:
          strip headings, bullets, bold/italic stars, arrows, pipes, and emojis
          expand number ranges (2-5 -> "2 to 5"), currency, percents, ordinals, years, numbers
      rejoin segments (on-screen text is never modified)

  function piper_utterances(text, max_chars=220):
      for each non-empty line in text:
          split on sentence punctuation [.!?]
          for any sentence longer than max_chars:
              split near max_chars at "; " -> ": " -> ", " -> " "
      return fragments containing at least one alphanumeric character
  ```

---

## Q34 — Stop Raw Markdown Links, URLs, & UUIDs From Triggering Piper "Running Water" (2026-12-19)
- **Area:** `lyceum/text_norm.py` · **Commit:** `0795571` · **Guard:** `tests/test_text_norm.py`, `tests/test_qa_batch4_2026_12_19.py`
- **Proof:** Live owner UAT on `Ryan (US Male)` passed all English prose cleanly but garbled back into "running water" whenever a pasted note contained a raw Markdown file link with a 36-character UUID path (`[qa_walk_2026-12-18.md](file:///.../718c1302-...)`). Because spaceless URLs and hex UUIDs cannot split cleanly at whitespace, `espeak-ng` expanded them into hundreds of unbroken slash, colon, letter, and digit phonemes that overflowed one Piper VITS call. Replacing Markdown links `[label](url)` with a readable spoken form of `label` and shortening bare `file:///`, `https://`, Windows drive paths, and long hex UUIDs to brief spoken cues (`"file link"`, `"web link"`, `"file path"`, `"id"`) removes the overflow while leaving on-screen text and backtick code spans untouched. Verified by unit tests and live `piper.exe` playback measurement on `Ryan (US Male)` at both `Slower` and `Normal` speeds.
- **Pseudocode:**
  ```text
  function _clean_link_label(label):
      if label ends with common code/doc extension (.md, .py, .txt, .json, .html, .ps1, .bat):
          drop extension
          replace "_" and digit-separating "-" with spaces
      return stripped label or "link"

  function _strip_links_and_urls(prose):
      replace [label](url_or_path)      -> _clean_link_label(label)
      replace file:///\S+               -> "file link" + preserved trailing punctuation
      replace https?://\S+ or www.\S+   -> "web link"  + preserved trailing punctuation
      replace C:\...\path               -> "file path" + preserved trailing punctuation
      replace 8-4-4-4-12 UUID or 12+hex -> "id"
      return prose
  ```

---

## Q35 — Widen Floating-Toolbar Speed Dropdown Pill to Prevent Emoji Clipping (2026-12-19)
- **Area:** `lyceum/labels.py`, `sentinel_personal_development.py` · **Commit:** `0795571` · **Guard:** `tests/test_qa_batch4_2026_12_19.py`, `tests/test_toolbar_groups.py`
- **Proof:** Owner live screenshots showed the floating toolbar's Speed box clipping `🐇 Faster` to `🐇 Faste▾` and `🐢 Slower` to `🐢 Slowe▾` because the picker width was hardcoded to `7` characters while `"🐢 Slowest"` is 10 characters plus a double-wide emoji. Adding `display_width()` and `widest_display()` to `lyceum/labels.py` counts wide emoji symbols as two character cells so controls size themselves from their true visual width instead of a magic number. Wiring `_speed_w = max(10, _labels.widest_display(self.READ_SPEEDS.keys()) + 1)` gives `🐇 Faster`, `🐢 Slower`, and `🐢 Slowest` full breathing room without pushing the `Voice` group off Row 1 at `1097 px`. Verified by a real-Tk font-pixel width test, `test_toolbar_groups.py`, and live `PrintWindow` inspection.
- **Pseudocode:**
  ```text
  function display_width(text):
      total = 0
      for ch in str(text):
          if ch in (U+FE0E, U+FE0F, U+200D): continue
          total += 2 if ord(ch) >= 0x2600 else 1
      return total

  function widest_display(labels):
      return max((display_width(x) for x in labels), default=0)

  in _build_floating_toolbar_widgets():
      _speed_w = max(10, _labels.widest_display(self.READ_SPEEDS.keys()) + 1)
      build Speed picker with width=_speed_w
  ```

---

## Q37 — Retire Unstable `en_US-ryan-medium`, Upgrade to 5 Stable Offline Voices, & Strip Backtick Emojis (2026-12-19)
- **Area:** `lyceum/tts_voices.py`, `lyceum/text_norm.py`, `scripts/install_tts.ps1` · **Commit:** `8ecd431` · **Guard:** `tests/test_tts_voices.py`, `tests/test_text_norm.py`, `tests/test_qa_batch5_2026_12_19.py`
- **Proof:** Live owner UAT across all four voices on the same Batch 4 paragraph proved that `Amy`, `Cori`, and `Alan` passed cleanly while only `en_US-ryan-medium` collapsed to `3.88–5.16 words/sec` even on a clean 17-word sentence with a trailing period, isolating a checkpoint-level duration-predictor defect inside `en_US-ryan-medium` plus leaked emojis (`🐢`, `🐇`) inside atomic backtick spans. Upgrading `MALE_VOICE` to `en_US-ryan-high` (`v1.0.0`, measured `2.06–2.82 w/s`), adding `en_US-joe-medium` (`Joe (US Male)`, `2.09–2.68 w/s`), and retiring `en_US-ryan-medium` via `RETIRED_VOICES` in both `sort_voice_filenames()` and `scripts/install_tts.ps1` removes the broken checkpoint permanently while expanding offline choice to five calm voices. Stripping `_NON_SPEECH_SYMBOLS` inside `_normalize_code_span()` stops emoji names from leaking out of backtick spans without disturbing code-token protection. Verified by headless unit tests, `scripts/ci_test_gate.py`, and live `piper.exe` synthesis across all five voices on the exact failing Batch 4 sentence.
- **Pseudocode:**
  ```text
  DEFAULT_VOICES = (en_US-amy-medium, en_US-ryan-high, en_US-joe-medium,
                    en_GB-cori-medium, en_GB-alan-medium)
  RETIRED_VOICES = (en_US-ryan-medium,)

  function sort_voice_filenames(files):
      exclude any file matching RETIRED_VOICES
      return *.onnx ordered by DEFAULT_VOICES first, then extras A-Z

  in scripts/install_tts.ps1:
      delete any .onnx / .onnx.json in manifest.retired before installing DEFAULT_VOICES

  function _normalize_code_span(code):
      strip _NON_SPEECH_SYMBOLS (emojis/pictographs)
      expand "_" -> " underscore ", "/" -> " slash ", collapse spaces
  ```

---

## Q38–Q40 — Matched `⏹ End` / `— Minimize` Controls, Unified Bar Symmetry, & `_FlowFrame.finalize()` Clipping Fix (2026-12-19)
- **Area:** `lyceum/session_front.py`, `sentinel_personal_development.py` · **Commit:** `8ecd431` · **Guard:** `tests/test_session_front.py`, `tests/test_qa_batch5_2026_12_19.py`
- **Proof:** On Study Workspace `End session` sat misaligned underneath `Minimize` on a separate bar, Main Dashboard lacked `Minimize` and duplicated `Chat`/`End session` at the bottom of `Check-In`, and `_FlowFrame.finalize()` shrank height back to one row without updating `_last_h` — silently clipping wrapped Study tabs (`🗒 Prompts`). Pinning matched `width=10` `⏹ End` and `— Minimize` buttons (identical `86x30 px` geometry, `End` left of `Minimize`) onto the top-right of both bars, anchoring `🤖 AI Chat` at slot #1 on both bars (`AI Chat -> Check-In -> ...` and `AI Chat -> Study Notes -> Journal -> ... -> Review -> Open -> Library -> Prompts`), and dropping inline `Check-In`'s redundant bottom row establishes one consistent left-to-right muscle memory across both windows. Updating `self._last_h = total_h` inside `_FlowFrame.finalize()` ensures wrapped Study rows expand cleanly at narrow widths (`1037 px`) while fitting all 11 tabs + controls on one row at `1200 px`. Verified by real-Tk pixel-equality tests (`test_qa_batch5_2026_12_19.py`) and live `PrintWindow` captures at both `1200 px` and `1037 px`.
- **Pseudocode:**
  ```text
  constants: WINDOW_END_LABEL = "⏹ End", WINDOW_MIN_LABEL = "— Minimize", WINDOW_CTRL_WIDTH = 10

  on BOTH Main Dashboard bar and Study Workspace top bar:
      pack right_ctrl (side=RIGHT) FIRST so narrow widths never starve controls:
          pack min_btn (side=RIGHT, width=WINDOW_CTRL_WIDTH)
          when sitting is active: pack end_btn (side=RIGHT, width=WINDOW_CTRL_WIDTH) left of min_btn
          when sitting ends:      end_btn.pack_forget()
      left-most slot #1: [🤖 AI Chat]
      slot #2 (opens active): [Check-In] on Main; [📝 Study Notes] on Study

  in _FlowFrame.finalize():
      self.configure(width=total_w, height=total_h)
      self._last_h = total_h   # keep _reflow() height-change detector in sync
      self._reflow()
  ```

---

## Q41 — Study Workspace Single-Row Top Bar (Choice A) & Live Due-Badge Reflow (2026-12-19 · 9:25 AM)
- **Area:** `lyceum/session_front.py`, `sentinel_personal_development.py` · **Commit:** `b6e2e76` (Nano Banana blueprint `e682c95`) · **Guard:** `tests/test_session_front.py`, `tests/test_qa_batch5_2026_12_19.py`
- **Proof:** Live owner QA on a 175%-scaled laptop (`1087 px` maximized logical width) confirmed the left seven dark Study tabs were 100% on point, while the live `🧠 Review (12)` badge pushed the row ~10 pixels over budget, leaving a ~68 px gap before `⏹ End` and dropping `🗒 Prompts` alone onto Row 2. Reordering the four colored pop-out tools to `📂 Open → 📚 Library → 🧠 Review (12) → 🗒 Prompts` with `padx=3` (all matching `30 px` height), trimming matched `⏹ End` / `— Minimize` controls to `width=9` (`75 × 30 px` on both Main Dashboard and Study), and calling `btn.master.reflow()` inside `_srs_update_review_badge()` eliminates both the gap and any badge-resize overlap. All 11 Study buttons plus both matched window controls now sit cleanly on Row 0 with ~50 px safety margin even with two-digit `Review (12)` counts. Verified by a real-Tk `1087 px` single-row proof (`test_qa_batch5_2026_12_19.py`), live `PrintWindow` inspection, and full `scripts/ci_test_gate.py`.
- **Pseudocode:**
  ```text
  STUDY_BAR_ORDER = (
      "🤖 AI Chat", "📝 Study Notes", "📅 Journal", "📌 Topics",
      "📒 Glossary", "📑 Commentary", "🗂 Card Grid",    # unchanged left block
      "📂 Open", "📚 Library", "🧠 Review", "🗒 Prompts",  # Choice A colored block
  )
  WINDOW_CTRL_WIDTH = 9   # 75 x 30 px matched on BOTH Main & Study

  in _srs_update_review_badge():
      btn.configure(text=f"🧠 Review ({n})" if n else "🧠 Review")
      if hasattr(btn.master, "reflow"):
          btn.master.reflow()
  ```

---

## Q42 — Preserve Commas Between Backtick Spans & Speak `75×30` as `75 by 30` (2026-12-19)
- **Area:** `lyceum/text_norm.py` · **Branch:** `antigravity/qa-batch7-toolbar-focus-notes-2026-12-19` · **Guard:** `tests/test_text_norm.py`, `tests/test_qa_batch7_2026_12_19.py`
- **Proof:** When prose listed multiple backtick code spans separated by `, ` (such as five Markdown filenames), `_strip_markdown_and_symbols()` ran its stray line-leading comma regex on each tiny inter-span fragment and deleted `", "`, gluing adjacent filenames into one 120-character spaceless word, while `75×30` passed the raw multiplication glyph to `espeak-ng`. Moving the line-leading comma cleanup to run once on real lines after rejoining segments preserves every mid-line comma separator without regressing leading-emoji cleanup. Expanding `_DIM_CROSS` (`\d × \d` → `"\1 by \2"`) in both prose and code spans makes dimensions speak cleanly. Verified by headless unit tests in `test_text_norm.py` and `test_qa_batch7_2026_12_19.py`.
- **Pseudocode:**
  ```text
  regex _DIM_CROSS = r"(\d[\d,]*(?:\.\d+)?)\s*×\s*(\d[\d,]*(?:\.\d+)?)"
  expand _DIM_CROSS -> "\1 by \2" in both _normalize_code_span() and _strip_markdown_and_symbols()

  in normalize_for_speech(text):
      split on atomic `code spans` and normalize each segment (NO per-fragment leading-comma strip)
      joined = "".join(segments)
      joined = re.sub(r"(?m)^[ \t]*,[ \t]+", "", joined)   # true line starts only
      return cleaned lines
  ```

---

## Q43 — Wire Green Add Directly to Study Notes & Remove Leftover Grey `+ New` (2026-12-19)
- **Area:** `sentinel_personal_development.py` · **Branch:** `antigravity/qa-batch7-toolbar-focus-notes-2026-12-19` · **Guard:** `tests/test_qa_batch7_2026_12_19.py`
- **Proof:** Study Notes had already retired its local Save and Delete buttons onto the floating toolbar traffic light, but `_study_add_from_toolbar()` omitted `tab == "study_notes"` and left an orphan grey `＋ New` button on the Study Notes header. Adding an explicit `study_notes` branch inside `_study_add_from_toolbar()` auto-saves any unsaved note body/title first so zero words are ever lost, calls `_new_study_note()` to open a fresh date-stamped entry, and posts visible status confirmation. Removing the leftover grey `＋ New` button keeps Add, Save, and Delete unified on the floating toolbar across Study Notes and Journal. Verified end-to-end against an isolated temp SQLite database in `test_qa_batch7_2026_12_19.py` and live `PrintWindow` inspection.
- **Pseudocode:**
  ```text
  in _study_add_from_toolbar():
      require self._study_workspace_visible()
      if active_tab == "study_notes":
          if editor body or cleaned title is non-empty:
              self._save_study_notes()
          self._new_study_note()
          self.set_status("📝 Ready for a new study note.")
          return True
  in _build_tab_study_notes():
      remove leftover header "＋ New" button
  ```

---

## Q44–Q46 — Airy `Format` Pill, Row-2 `Toolbar` (`Tour`/`Undock`) Card, & Traveling `Focus` Card (2026-12-19)
- **Area:** `lyceum/toolbar_layout.py`, `sentinel_personal_development.py` · **Branch:** `antigravity/qa-batch7-toolbar-focus-notes-2026-12-19` · **Guard:** `tests/test_toolbar_layout.py`, `tests/test_toolbar_groups.py`, `tests/test_qa_batch7_2026_12_19.py`
- **Proof:** The floating toolbar's `Format` box hardcoded width `11` (crowding 12-character `OpenDyslexic`), the upper-right `Tour`/`Undock` rail consumed ~115 px of Row-1 width while leaving Row 2 half empty, and Study Workspace needed a separate horizontal strip to display the active sitting focus. Sizing `Format` from `max(13, widest_display(presets) + 1)`, moving `❓ Tour` and `⇱ Undock` side-by-side into a matching rounded `Toolbar` card behind `Actions`, and placing a fixed-height (`308×38` inner, steady `10 pt` bold 2-line wrap) `Focus` card behind `Toolbar` fills Row 2 cleanly at `1097 px` (`[Text, Actions, Toolbar, Focus]`), keeps `Focus` immune to `A−`/`A+` zoom, and reclaims ~28 px of vertical writing space in Study by dropping the duplicate banner strip. Verified by `test_toolbar_layout.py`, `test_toolbar_groups.py`, `test_qa_batch7_2026_12_19.py`, and live `PrintWindow` captures on Main (`1097 px`) and Study (`1087 px`).
- **Pseudocode:**
  ```text
  TOOLBAR_GROUPS = Tier 0 (Dictate, Read, Voice) | Tier 1 (Text, Actions, Toolbar, Focus)

  in _build_floating_toolbar_widgets(parent):
      remove right shell_rail & _ftb_right_divider
      Format pill width = max(13, widest_display(preset_names) + 1)
      Group 6 "Toolbar": side-by-side [❓ Tour] [⇱ Undock] inside _ftb_group(body, "Toolbar")
      Group 7 "Focus":   fixed 308x38 pack_propagate(False) frame inside _ftb_group(body, "Focus")
                         holding steady 10 pt bold 2-line wrapped Label(textvariable=_ftb_focus_var)

  in _refresh_session_end_button(state):
      _ftb_focus_var.set(format_focus_banner(task, needs))
      _ftb_focus_lbl.configure(fg=FG_TEXT if needs else FG_MUTED)
  ```

---

## Q47 — `_FlowFrame` Child-Settle Race (Squashed Dropdown Pills, `Highlight → H`, & Undock Height Spike) (2026-12-20)
- **Area:** `lyceum/toolbar_layout.py`, `sentinel_personal_development.py` · **Branch:** `antigravity/qa-batch8-dpi-toolbar-focus-2026-12-20` · **Guard:** `tests/test_toolbar_layout.py`, `tests/test_toolbar_groups.py`
- **Proof:** On Windows High-DPI launches and docks, `_FlowFrame.finalize()` measured five-layer nested `OptionMenu` pickers before Tk propagated their sizes and `_reflow()` only re-ran when `total_h` changed, freezing `Read` at `270 × 78` (slicing `Highlight` to `H`) and crushing Row-1 dropdown pills to `6 px`; undocking also briefly mapped the floating Toplevel at `200 px` wide and locked it at `757 px` tall. Flushing `update_idletasks()` before measuring in `finalize()`, tracking every child's `(key, width, height, tier)` via `items_signature()`, and scheduling bounded `after_idle` + `<Map>` settle checks snaps every card to its full size even when bar height stays unchanged. Calling `finalize()` synchronously when docked and withdrawing the floating Toplevel until `_ftb_size_to_contents()` completes keeps undocked height compact (`1452 × 233` at 175% DPI) with zero ghost frames. Verified by real-Tk settle/High-DPI gates in `test_toolbar_groups.py`, live High-DPI `PrintWindow` captures (Main, Study, Undocked), and `scripts/ci_test_gate.py` (`1,421` passing, `0` skipped).
- **Pseudocode:**
  ```text
  function items_signature(strip_width, items):
      return (strip_width, tuple((it.key, it.width, it.height, it.tier) for it in items))

  in _FlowFrame.finalize():
      update_idletasks()
      measure items -> configure natural (width, height)
      if winfo_width() <= 1:
          notify _on_reflow(total_h) if height changed; schedule idle settle; return
      _reflow(); schedule idle settle

  in _FlowFrame._reflow():
      place every item; notify _on_reflow(total_h) if total_h != _last_h
      sig = items_signature(width, items)
      if sig != _last_sig:
          _last_sig = sig
          after_idle(_run_settle)   # bounded to 6 passes; re-runs _reflow() if any child grew

  in _floating_toolbar_undock():
      win = Toplevel(root); win.withdraw()
      build widgets; _ftb_size_to_contents(win); win.deiconify()
  ```

---

## Q48 — DPI-Scaled Extended `Focus` Card & 2-Line Pixel Fit (2026-12-20)
- **Area:** `lyceum/toolbar_layout.py`, `sentinel_personal_development.py` · **Branch:** `antigravity/qa-batch8-dpi-toolbar-focus-2026-12-20` · **Guard:** `tests/test_toolbar_layout.py`, `tests/test_toolbar_groups.py`
- **Proof:** Under real Windows 175% High-DPI (`enable_high_dpi_awareness()`), `Segoe UI 10 bold` needs `31 px` per line (`62 px` for 2 lines), so Batch 7's hardcoded `308 × 38` `pack_propagate(False)` box chopped Line 1 off and sliced Line 2 horizontally in half. Computing the inner box from live font metrics via `focus_box_geometry(linespace, char_width, lines=2, chars_per_line=43)` extends `Focus` cleanly to `602 × 70 px` at 175% DPI (`344 × 42 px` at 100% DPI), matching Row 2's height with zero extra toolbar rows. Fitting every active-sitting update through `fit_focus_lines(text, wraplength, font.measure, max_lines=2)` guarantees crisp 2-line wrapping with clean `…` overflow and makes vertical clipping mathematically impossible at any DPI. Verified by headless unit tests in `test_toolbar_layout.py`, the 175%-DPI real-Tk gate in `test_toolbar_groups.py`, and live High-DPI `PrintWindow` captures across Main, Study, and Undocked.
- **Pseudocode:**
  ```text
  function focus_box_geometry(linespace, char_width, lines=2, chars_per_line=43):
      box_w = max(300, round(char_width * chars_per_line))
      box_h = max(12, linespace) * lines + 8
      return FocusBoxSpec(width=box_w, height=box_h, wraplength=box_w - 12, max_lines=lines)

  function fit_focus_lines(text, max_width, measure_fn, max_lines=2):
      greedily wrap words while measure_fn(line) <= max_width
      if words remain on final line: trim trailing words/chars + "…" inside max_width
      return "\n".join(lines)

  in _build_floating_toolbar_widgets & _refresh_session_end_button:
      spec = focus_box_geometry(focus_font.metrics("linespace"), focus_font.measure("n"))
      size focus_box to (spec.width, spec.height); set _ftb_focus_var to fit_focus_lines(...)
  ```

---

## Q49 — Unified Library Top Bar Matching Study Workspace (2026-12-20)
- **Area:** `lyceum/session_front.py`, `sentinel_personal_development.py` · **Branch:** `antigravity/qa-batch9-library-bar-2026-12-20` · **Guard:** `tests/test_session_front.py`, `tests/test_qa_batch9_library_bar_2026_12_20.py`
- **Proof:** The Library window previously stranded its controls in an upside-down bottom bar while leaving a dead empty `lib_tools` frame at the top, scrambled Study tab order (`AI Chat` buried, `Journal` at the far right, `Card Grid` missing), mixed taller `10 pt` Library tools with shorter `9 pt` tabs in a non-wrapping row, and lacked a top-right `— Minimize` bookend. Sharing `STUDY_DARK_TABS` (`🤖 AI Chat` through `🗂 Card Grid`) and `LIBRARY_TOOLS` (`➕ Add files…`, `🧠 Harvest terms`, `🌧 Ambience`) in `lyceum/session_front.py` guarantees one canonical left-to-right order across Study and Library. Replacing the empty top strip and bottom row inside `open_library()` with a `_FlowFrame` top bar plus right-hand `— Minimize` bookend and calling `reflow()` inside `_ambience_sync_button()` delivers uniform `57 px` High-DPI button heights on one crisp row, clean multi-row wrapping when narrow, and uninterrupted vertical space for books and reading. Verified by `test_session_front.py`, `test_qa_batch9_library_bar_2026_12_20.py`, live High-DPI `PrintWindow` captures (standalone and docked), and `scripts/ci_test_gate.py` (`1,424` passing, `0` skipped).
- **Pseudocode:**
  ```text
  STUDY_DARK_TABS = (ai_chat, study_notes, journal, topics, glossary, commentary, grid)
  LIBRARY_TOOLS   = (add_files, harvest, ambience)

  in open_library():
      remove dead empty lib_tools strip and legacy side=BOTTOM btn_row
      pack lib_top at side=TOP directly under Library header
      pack lib_ctrl (side=RIGHT) FIRST with [— Minimize] (width=WINDOW_CTRL_WIDTH, pady=5)
      pack lib_bar (_FlowFrame, side=LEFT, fill=BOTH, expand=True)
      add all 7 STUDY_DARK_TABS (dark, 9 pt bold, pady=5) then 3 colored LIBRARY_TOOLS (same height)
      call lib_bar.finalize() and schedule after(0, lib_bar.finalize)

  in _ambience_sync_button():
      update button label for active/idle bed
      if isinstance(btn.master, _FlowFrame): btn.master.reflow()
  ```

---

## Q50 — Pure Traffic-Light Book Management (Retire `📂 Open` & `➕ Add files…`) (2026-12-20)
- **Area:** `lyceum/session_front.py`, `sentinel_personal_development.py` · **Branch:** `antigravity/qa-batch10-traffic-light-only-2026-12-20` · **Guard:** `tests/test_session_front.py`, `tests/test_qa_batch5_2026_12_19.py`, `tests/test_qa_batch9_library_bar_2026_12_20.py`
- **Proof:** Having `📂 Open` on the Study bar and `➕ Add files…` on the Library bar duplicated the floating toolbar's universal green **🟢 Add** lamp (which already runs `_library_add_files()` inside Library alongside Explorer drag-and-drop), cluttering both top bars with extra buttons. Removing `📂 Open` from `STUDY_BAR_ORDER` / `open_study_workspace()` and `➕ Add files…` from `LIBRARY_TOOLS` / `open_library()` makes the floating toolbar traffic light (**🟢 Add** · **🟡 Save** · **🔴 Delete**) the single consistent go-to control across every room while leaving 10 crisp buttons on Study and 9 on Library. Focusing Library's search input (and updating `_ftb_last_focus_target`) on both initial open and re-lift ensures clicking **🟢 Add** or **🔴 Delete** targets Library immediately even when the toolbar is docked on Study or Main. Verified by headless contracts, real-Tk first-click traffic-light routing tests, live High-DPI `PrintWindow` captures, and `scripts/ci_test_gate.py` (`1,424` passing, `0` skipped).
- **Pseudocode:**
  ```text
  STUDY_BAR_ORDER   = 7 dark STUDY_DARK_TABS + ("📚 Library", "🧠 Review", "🗒 Prompts")
  LIBRARY_TOOLS     = (("harvest", "🧠 Harvest terms"), ("ambience", "🌧 Ambience"))
  LIBRARY_BAR_ORDER = 7 dark STUDY_DARK_TABS + LIBRARY_TOOLS labels

  in open_study_workspace():
      omit "📂 Open" button from tabbar (keep open_file() helper intact)

  in open_library():
      omit "➕ Add files…" button from lib_bar (keep _library_add_files() wired to toolbar 🟢 Add)
      save self._library_search_entry = search_entry
      on open AND on re-lift of existing Library window:
          self._ftb_last_focus_target = search_entry
          search_entry.focus_set()
  ```

---

## Q51 — Complete 3-Window Symmetry: Matched `[⏹ End]` Beside `[— Minimize]` in Library (2026-12-20)
- **Area:** `lyceum/session_front.py`, `sentinel_personal_development.py` · **Branch:** `antigravity/qa-batch11-library-end-bookend-2026-12-20` · **Guard:** `tests/test_session_front.py`, `tests/test_qa_batch9_library_bar_2026_12_20.py`
- **Proof:** Main Dashboard and Study Workspace both displayed matched `[⏹ End]` and `[— Minimize]` right-hand bookends, while Library's unified top bar only carried `[— Minimize]`, breaking visual symmetry and requiring a window switch to end a sitting. Defining `SESSION_END_BUTTON_ATTRS` in `lyceum/session_front.py` and wiring `_library_session_end_btn` inside Library's `lib_ctrl` frame (with identical `WINDOW_END_LABEL`, `WINDOW_CTRL_WIDTH = 9`, `padx=4`, `pady=5`, and clean reset on close) aligns all three primary windows pixel-for-pixel. Driving visibility through `_refresh_session_end_button()` keeps Library's `[⏹ End]` live-synced with Main and Study whenever a sitting starts, edits, or ends. Verified by headless contracts, real-Tk 3-window pixel-parity tests, live High-DPI `PrintWindow` capture, and `scripts/ci_test_gate.py` (`1,425` passing, `0` skipped).
- **Pseudocode:**
  ```text
  SESSION_END_BUTTON_ATTRS = (
      ("_session_end_button",      3),
      ("_study_session_end_btn",   0),
      ("_library_session_end_btn", 0),
  )

  in open_library():
      pack _library_min_btn at side=RIGHT inside lib_ctrl
      create _library_session_end_btn (WINDOW_END_LABEL, width=WINDOW_CTRL_WIDTH,
                                       command=open_session_end_wizard)
      call _refresh_session_end_button(_load_handoff_state())
      on close: clear _library_session_end_btn and _library_min_btn to None

  in _refresh_session_end_button(state):
      for attr, pady in SESSION_END_BUTTON_ATTRS:
          show button at side=RIGHT, padx=(0, 3), pady=pady when active; pack_forget when idle
  ```

---

## Q52 — Prompt Library Pure Traffic Light (Option A: Zero Bottom Clutter) (2026-12-20)
- **Area:** `lyceum/prompt_archive.py`, `sentinel_personal_development.py` · **Branch:** `antigravity/qa-batch12-prompt-library-traffic-light-2026-12-20` · **Guard:** `tests/test_prompt_archive.py`, `tests/test_qa_batch12_prompt_library_traffic_light_2026_12_20.py`
- **Proof:** Prompt Library previously duplicated the docked Floating Toolbar Traffic Light with three bottom buttons (`➕ Add`, `+ New`, and `📋 Paste → Response`) while wiring `🟡 Save` backward so it refused brand-new entries and told the user to click `➕ Add`. Adding pure decision functions (`missing_prompt_fields`, `classify_prompt_add`, `classify_prompt_save`) in `lyceum/prompt_archive.py` aligns Prompt Library with Study Notes and Journal: `🟢 Add` auto-saves edits and opens a fresh blank prompt (or safely records a completed new draft / preserves a partial draft without wiping text), `🟡 Save` records both brand-new and edited prompts, and `🔴 Delete` safely archives to Markdown plus the database. Removing all three legacy bottom buttons and the dead paste helper frees vertical height for the 50/50 gridded Prompt and Response boxes (which already carry right-click Paste and `Ctrl+V`), while focusing the Title box on open and re-lift ensures immediate Click #1 routing even when undocked. Verified by headless kernel tests, real-Tk Traffic Light & 28pt scaling tests, live High-DPI `PrintWindow` capture, and `scripts/ci_test_gate.py` (`1,432` passing, `0` skipped).
- **Pseudocode:**
  ```text
  function classify_prompt_add(current_id, title, prompt, response):
      if current_id is not None: return "save_and_new"
      if all three fields non-empty: return "record_new"
      if any field non-empty: return "keep_editing_draft"
      return "ready_blank"

  function classify_prompt_save(current_id, title, prompt, response):
      if current_id is not None: return "update_existing"
      if missing_prompt_fields(title, prompt, response) is empty: return "insert_new"
      return "missing_fields"

  in open_prompt_library():
      remove legacy bottom button row (➕ Add, + New, 📋 Paste → Response)
      keep Title, Prompt, Response with _attach_clipboard_menu + Ctrl+V + _set_mic_target
      on open AND on re-lift: focus _prompt_lib_title_entry and set _ftb_last_focus_target

  in _prompt_lib_add_from_toolbar()  (🟢 Add): dispatch via classify_prompt_add(...)
  in _prompt_lib_save_from_toolbar() (🟡 Save): dispatch via classify_prompt_save(...)
  in _prompt_lib_remove_from_toolbar() (🔴 Delete): archive safely to Prompt Archive + DB
  ```

---

## Q53 — Companion Memory Review (Option A: Docked Toolbar, Plain-English Memory Timers, Safe Retire & Glossary Sync) (2026-12-20)
- **Area:** `lyceum/srs.py`, `sentinel_personal_development.py` · **Branch:** `antigravity/qa-batch13-memory-review-companion-2026-12-20` · **Guard:** `tests/test_srs.py`, `tests/test_qa_batch13_memory_review_companion_2026_12_20.py`
- **Proof:** `Memory Review` previously exposed unexplained Anki button jargon (`1 Again · 2 Hard · 3 Good · 4 Easy`) that read like question-difficulty choices, lacked Floating Toolbar docking for read-aloud (`▶ Read`) and `A−/A+` legibility, provided no way to retire unwanted cards (even after deleting a term from Glossary), and immediately erased its own comeback confirmation inside `_next_card()`. Adding pure formatting, non-mutating FSRS interval previews (`preview_rating_intervals`), and source-retirement helpers (`retire_by_source`, `retire_missing_sources`) in `lyceum/srs.py` turns the four buttons into plain-English companion timers (`1 Still learning (1 min)`, `2 Tough (~6 mins)`, `3 Got it! (~10 mins)`, `4 Know it cold (8 days)`) with a 1-line companion helper and keeps Glossary deletions synced automatically. Replacing static card labels with a scrollable read-only `tk.Text` surface enrolled in `_apply_study_legibility()`, `_mic_target`, `_floating_toolbar_dock_to("srs_review")`, and `_srs_review_remove_from_toolbar()` enables all 5 offline voices with follow-along highlight, live zoom/OpenDyslexic formatting, one-click `🔴 Delete` card retirement (`suspended=1`, never destroying history), and a persistent bottom confirmation bar. Verified by headless SRS tests, real-Tk UI/Glossary-sync tests, live High-DPI `PrintWindow` capture, and `scripts/ci_test_gate.py` (`1,440` passing, `0` skipped).
- **Pseudocode:**
  ```text
  REVIEW_RATING_CHOICES = (1:"1  Still learning", 2:"2  Tough", 3:"3  Got it!", 4:"4  Know it cold")

  function format_interval_short(days):
      mins = max(0, days) * 1440
      if mins < 1.5: return "1 min"
      if mins < 59.5: return f"~{round(mins)} mins"
      if days < 1.0: return "~1 hr" / f"~{hrs} hrs"
      if days < 1.5: return "1 day"
      if days < 30.0: return f"{round(days)} days"
      return "~1 month" / f"~{months} months"

  in SRSService:
      preview_rating_intervals(card_id) -> simulate ratings 1..4 on Card copy (read-only)
      retire_by_source(source_kind, source_ref) -> UPDATE memory_cards SET suspended=1
      retire_missing_sources(source_kind, active_refs) -> suspend orphaned source cards

  in open_srs_review():
      sync_from_glossary(rows) AND retire_missing_sources("glossary", active_terms)
      dock Floating Toolbar to "srs_review" (restore to "main" on close)
      render card inside read-only tk.Text enrolled in _apply_study_legibility & _mic_target
      on _show_answer(): show helper + populate 4 buttons with live preview_rating_intervals
      on _rate() / _retire_current(): preserve feedback banner across _next_card(clear_feedback=False)
      wire _srs_review_remove_from_toolbar() (🔴 Delete) -> confirm & suspend_card(card_id, True)

  in _delete_glossary_selected():
      DELETE FROM glossary; svc.retire_by_source("glossary", term); update review badge + open queue
  ```

---

## Q54 — AI Chat Calm Local Specialist Overhaul (Path 1: Strict Word Budget, Single-Focus Picker, 2-Turn Memory & Legibility) (2026-12-21)
- **Area:** `lyceum/chat_specialist.py`, `ai_brain.py`, `sentinel_personal_development.py` · **Branch:** `antigravity/qa-batch14-ai-chat-local-specialist-2026-12-21` · **Guard:** `tests/test_chat_specialist.py`, `tests/test_qa_batch14_ai_chat_local_specialist_2026_12_21.py`, `tests/test_ai_chat_send_gate.py`
- **Proof:** AI Chat previously dumped up to six unbounded background sources (Library, Attachment, OneDrive, Card Grid, Planner, Web Search) into `llama3.2:3b`'s `2048`-token cup with no combined cap and no visible word meter, causing Ollama to silently truncate prompts and drift while sending zero prior turns (total amnesia on follow-ups), pushing cloud-model `Prompt Coach` boilerplate, omitting `A−/A+` & `OpenDyslexic` legibility, and auto-reading replies unexpectedly. Adding the pure turn packager `lyceum/chat_specialist.py` (`assemble_local_turn`, `trim_to_token_budget`, `apply_quick_job`, `budget_meter_state`) and backwards-compatible multi-turn `history` support in `ai_brain.py` guarantees mathematically that `system + single Look-In context + up to 2 recent turns + user prompt` never overflows `num_ctx`, refusing oversized drafts honestly before sending and marking any trimmed context explicitly. Rebuilding `_build_tab_ai_chat()` around one explicit `"Look in:"` picker (`Just my message`, `My Card Grid`, `My Library`, `Attached file`), four Small-Model Quick Jobs (`Tidy text`, `Key points`, `Title note`, `Find card`), a live word-budget meter, live `A−/A+` & `Format` enrollment on both chat history and input, and an opt-in `🔊 Auto-Read` checkbox aligns the UI cleanly with what the local 3B model excels at. Verified by headless kernel tests, real-Tk UI/isolation/memory tests, live High-DPI `PrintWindow` capture, and `scripts/ci_test_gate.py` (`1,451` passing, `0` skipped).
- **Pseudocode:**
  ```text
  LOOK_IN_SOURCES = ("none":"💬 Just my message", "cards":"🗂 My Card Grid",
                     "library":"📚 My Library",   "file":"📎 Attached file")
  QUICK_JOBS      = ("tidy", "keypoints", "title", "find_card")

  function assemble_local_turn(prompt, budget, system, context, history_turns, max_turns=2):
      if estimate_tokens(prompt) > budget.prompt_tokens:
          return TurnPlan(fits=False, refusal_text=prompt_budget.refusal(prompt, budget))
      remaining = budget.prompt_tokens - estimate_tokens(prompt)
      cap_ctx = remaining if no history else int(remaining * 0.70)
      final_ctx, trimmed = trim_to_token_budget(context, cap_ctx)
      remaining -= estimate_tokens(final_ctx)
      keep newest turns from history_turns[-max_turns:] while turn_tokens <= remaining
      return TurnPlan(fits=True, ..., used_tokens <= budget.prompt_tokens)

  in ai_brain.LocalBrain.ask(..., history=None):
      messages = [system] + valid (user/assistant) history messages + [user]

  in _build_tab_ai_chat():
      retire Web search / OneDrive / Draft / Improve rubric clutter from default bar
      wire Quick jobs, Look in picker, live word meter (<KeyRelease> + <<Modified>>),
           opt-in 🔊 Auto-Read (default False), Clear Chat (resets 2-turn memory),
           and enroll _ai_chat_history & _ai_chat_input in _apply_study_legibility()
  ```

---

## Q55 — AI Chat High-DPI & OpenDyslexic Layout Repair (5-Row Grid, Compact Composer, Locked `Send`) (2026-12-21)
- **Area:** `lyceum/chat_specialist.py`, `sentinel_personal_development.py` · **Branch:** `antigravity/qa-batch15-ai-chat-hidpi-layout-2026-12-21` · **Guard:** `tests/test_chat_specialist.py`, `tests/test_qa_batch14_ai_chat_local_specialist_2026_12_21.py`
- **Proof:** On 175% Windows High-DPI with `OpenDyslexic` zoomed large and the Floating Toolbar docked on Study Workspace, `chat_input`'s default `width=80` packed before `btn_send` shoved `Send` off the right edge, its 4-line `28–32 pt` height crushed `chat_history` to `0 px` while slicing `Quick jobs` underneath the header, and an inner `AI Chat` header duplicated Study's outer room sign. Adding `input_legibility_spec()` in `lyceum/chat_specialist.py` honors the owner's accessible font family in the composer while capping input size at `16 pt` with compact `2 px` spacing, letting `chat_history` scale freely to full `32 pt OpenDyslexic` inside an explicit 5-row `grid` (`row 1: weight=1, minsize=140`). Setting `width=1, height=2` with a vertical scrollbar on `chat_input`, packing `btn_send` FIRST on the right, and slimming Row 0 into a single utility bar mathematically guarantees `Send`, `Quick jobs`, `Look in:`, the word meter, and roomy Chat History stay 100% visible at every DPI and zoom size. Verified by a `32 pt OpenDyslexic` real-Tk gate, live 175% High-DPI `OpenDyslexic 28 pt` `PrintWindow` capture (`HIST_H=297 px`, `SEND_W=104 px`, `QUICK_OK=True`), and `scripts/ci_test_gate.py` (`1,452` passing, `0` skipped).
- **Pseudocode:**
  ```text
  function input_legibility_spec(spec, max_size=16):
      return {family: spec.family, size: min(max_size, max(12, spec.size)),
              spacing1: 2, spacing3: 2, wrap: "word"}

  in _build_tab_ai_chat(parent):
      layout = Frame(parent); layout.pack(fill=BOTH, expand=True)
      layout.grid_columnconfigure(0, weight=1)
      layout.grid_rowconfigure(1, weight=1, minsize=140)
      Row 0: slim utility bar ("Local Specialist · offline" | Auto-Read | Clear Chat)
      Row 1: history_frame (chat_history width=1, height=4, full 12-32pt OpenDyslexic)
      Row 2: quick_bar (Quick jobs)
      Row 3: context_bar (Look in + Attach + live word meter)
      Row 4: input_frame -> pack btn_send (side=RIGHT) FIRST, scrollbar (side=RIGHT),
             chat_input (width=1, height=2, input_legibility_spec, side=LEFT, expand=True)
  ```

---

## Q56–Q77 — Universal Follow-Me Floating Toolbar, Campus HCI Skill, Dashboard/Plan/Track Overhaul & Clean IP Scrub (2026-12-23)
- **Area:** `.claude/skills/modern-hci-ux/SKILL.md`, `lyceum/room_dock.py`, `lyceum/util.py`, `lyceum/first_screen.py`, `lyceum/reward_engine.py`, `lyceum/focus_arrival.py`, `lyceum/job_readiness.py`, `sentinel_personal_development.py` · **Branch:** `antigravity/qa-batch16-campus-ux-follow-me-toolbar-2026-12-23` · **Guard:** `tests/test_qa_batch16_campus_ux_2026_12_23.py`, `tests/test_qa_batch5_2026_12_19.py`
- **Proof:** Live 175% High-DPI walkthroughs across Check-In, City Gates, Goals, all thirteen Plan drawers, and Track exposed a shared structural defect: secondary windows lacked explicit Follow-Me toolbar registration (letting background Study Notes hijack Traffic Light clicks, leaving redundant inline CRUD buttons everywhere, stranding four delete helpers, and leaving blank toolbar slabs or Windows `WM_SETFOCUS` root bounces when switching rooms), while fixed pixel widths, missing `<MouseWheel>` bindings, non-atomic saves, `-topmost` slideshows, and leftover third-party coach/trademark names broke Fluent 2, WCAG 2.2 AA, and Store readiness. Extracting UI-free policy helpers into `lyceum/room_dock.py` and wiring `_register_dockable_room()` with collapsed vacant dock hosts, explicit per-room Traffic Light handlers, focus-verified `<FocusIn>` debouncing (ignoring transient root bounces right after an explicit room open), and `_study_owns_toolbar()` anti-hijack guards gives every dockable room one consistent 2-row home base without touching calm no-toolbar rooms (`Focus Block`, `Vision` slideshow). Rebuilding the pinned Dashboard header/tabs, all thirteen Plan drawers, Track's four Store-safe pillars (with sorted horizontal Time Log bars and undo), and clean-IP copy under the new `.claude/skills/modern-hci-ux/SKILL.md` standard resolved every clipping, scrolling, contrast, right-click paste, and naming defect in one cohesive pass. Verified via 15 new pure-core and real-Tk tests, 9/9 live 175% High-DPI `PrintWindow` Follow-Me captures, and `scripts/ci_test_gate.py` (`ran 1467 | failures 0 | errors 0 | skipped 0`).
- **Pseudocode:**
  ```text
  NON_DOCKABLE_ROOMS = {"focus_mode", "vision_slideshow"}

  function should_auto_dock(room_key, user_undocked, current_dock_key):
      if user_undocked or not room_key or room_key in NON_DOCKABLE_ROOMS:
          return False
      return room_key != current_dock_key

  in _register_dockable_room(key, win, actions=None, auto_dock=True):
      registered_rooms[key] = win
      if actions: room_actions[key] = copy(actions)
      bind <FocusIn> -> _ftb_on_room_focus(key, win)   # 60 ms debounced; ignores root bounce < 0.5s after explicit open
      bind <Destroy> -> unregister key if matching win
      if auto_dock:
          if win is not root: win.lift(); win.focus_set()
          record (last_open_dock_key=key, last_open_dock_ts=now)
          _floating_toolbar_dock_to(key)   # pack_forget() vacated host so no empty slab remains

  in _ftb_on_room_focus -> _perform():
      if root.focus_get().winfo_toplevel() is not win: return   # focus moved on
      _floating_toolbar_dock_to(key)

  in _study_owns_toolbar():
      return _study_workspace_visible() and _ftb_should_act_on(_study_win, "study")

  in _ftb_dispatch_registered(verb):
      route to room_actions[active_key][verb] -> Goals hooks on main/goals -> Study only if _study_owns_toolbar()
  ```

---

## Priority Table Do Now — Deduplicate Repeated Primary Task Lines (`front_do_now`) (2026-12-25)
- **Area:** `lyceum/session_front.py` · **Branch:** `antigravity/fix-front-do-now-dedup-2026-12-25` · **Guard:** `tests/test_session_front.py`
- **Proof:** Opening or refocusing the Priority Table called `front_do_now(body, primary)` in `lyceum/session_front.py`, which only dropped an existing open Do Now line when its normalized text exactly equaled `primary`, allowing corrupted lines containing the primary task plus extra repeated text to survive beneath the newly fronted copy. Adding `_contains_primary(item, key)` checks exact matches, glued repetitions (`item.startswith(key) and key in item[len(key):]`), and whole-phrase word-boundary matches (`(?<!\w)key(?!\w)` when alphanumeric) so corrupted duplicates are cleanly replaced by one `[ ] <primary>` line while shorter distinct tasks, unrelated words sharing substring letters (e.g., `"Read"` vs `"Bread"`), checked `[x]`/`[X]` history lines, and source/timestamp metadata stay untouched. Co-designed from Mistral's pseudocode contract and hardened with word-boundary guards before coding. Verified by 3 new headless regression tests in `tests/test_session_front.py` (corrupted tails, idempotency, shorter tasks, word boundaries, and `[x]` history) and full `scripts/ci_test_gate.py` (`ran 1490 | failures 0 | errors 0 | skipped 0`).
- **Pseudocode:**
  ```text
  function _contains_primary(item, key):
      if not key or not item: return False
      if item == key: return True
      if item.startswith(key) and key in item[len(key):]: return True
      prefix_guard = "(?<!\\w)" if key[0] is word char else ""
      suffix_guard = "(?!\\w)"  if key[-1] is word char else ""
      return regex_search(prefix_guard + escape(key) + suffix_guard, item) is not None

  function front_do_now(body, primary):
      if primary is blank: return body.rstrip("\n")
      key = normalize(primary)
      for each line in body:
          if open item (starts with "[ ]" or "•"):
              item = normalize(line without bullet)
              if _contains_primary(item, key) or item in seen: skip line
              else: seen.add(item); keep line
          else:
              keep line   # checked [x]/[X] history and metadata lines stay
      drop leading blank lines; return "[ ] " + primary + ("\n" + kept if kept else "")
  ```

---

## QA Batch 17 (`#1`, `#3` Journal + Study Notes, `#4`, `#5`, `#6`, `#7`, `#8` Phase 1) — Draft-Until-Save Parity, Wrapping Primary Task, Intention Fix, Plan Order, Compass Consolidation & Per-Goal Today's Goals (2026-12-29)
- **Area:** `lyceum/paste_norm.py`, `lyceum/draft_state.py`, `lyceum/focus_arrival.py`, `lyceum/ten_goals_view.py`, `lyceum/toolbar_layout.py`, `lyceum/db/study_db.py`, `sentinel_personal_development.py` · **Branch:** `antigravity/qa-batch17-journal-notes-plan-goals-2026-12-29` · **Guard:** `tests/test_qa_batch17_2026_12_29.py`, `tests/test_intention_card.py`, `tests/test_focus_arrival.py`, `tests/test_qa_batch7_2026_12_19.py`
- **Proof:** Multi-line paste into Check-In's single-line Entry dropped newlines without spaces and clipped long tasks on both the field and the Row-2 Focus card, while Journal and Study Notes wrote behind the user's back on Green Add / autosave timers (and Study Notes Yellow Save mistakenly called `_save_notes()` for `NOTES_FILE` instead of `_save_study_notes()` for SQLite), Intention aborted on an undefined `_primary`, Quick Start / Focus Block sat mid-Plan with `"Do it now!"`, Your Compass duplicated Goals' Vision/Why/Methods/Obstacles fields, and Daily 10 Goals lacked a per-goal context bar. Replacing `task_entry` with `_WrappingSingleLineField` + `lyceum/paste_norm.py` + `wrap_focus_full` + `_FlowFrame.finalize()` height-reset fixed `#1` and narrow-bar clipping; extracting `lyceum/draft_state.py` gave both Journal and Study Notes identical draft-until-Save, multiple-entries-per-day SQLite behavior (`#3`); porting `loaded_primary_task` fixed `#4`; moving Quick Start / Focus Block to the end of Plan with `"Ready when you are"` fixed `#5`; adding additive `if_then`/`measurement` columns on `goals` consolidated `#6`; and retitling `Today's Goals` with an additive `goal_daily_steps` table and persistent `active_goal_id` banner delivered `#7` + `#8` Phase 1. Verified via 13 new pure-core + real-Tk tests, 5 live 175% High-DPI `PrintWindow` captures, and full zero-skip `scripts/ci_test_gate.py` (`ran 1506 | failures 0 | errors 0 | skipped 0`).
- **Pseudocode:**
  ```text
  #1 Paste & Focus Wrap:
      normalize_single_line_paste(raw) -> replace CR/LF/TAB/U+2028/U+2029 with " ", collapse spaces, strip
      _WrappingSingleLineField(tk.Text): wrap=WORD, height 2..4, intercept <<Paste>> -> normalize_single_line_paste
      wrap_focus_full(text, max_width, measure_fn, min_lines=2, max_lines=6) -> wrap full text, grow Focus box height
      _FlowFrame.finalize(): reset _last_h = 0 before _reflow() so wrapped height is never stuck at 2-row natural_h

  #3 Journal + Study Notes Draft-Until-Save Parity:
      is_study_note_blank(title, body, auto_stamp) -> True when body empty and title empty or equals untouched auto_stamp
      plan_add_action(current_id, is_dirty, is_blank):
          if is_dirty and not is_blank: return "warn_unsaved"    # protect text; 0 DB writes
          return "open_blank_draft"                               # id=None, clear box, 0 DB writes
      plan_save_action(current_id, is_blank):
          if current_id is None and is_blank: return "refuse_empty"
          return "insert" if current_id is None else "update"
      disable timed autosave on Journal & Study Notes; wire _study_notes_save_from_toolbar -> _save_study_notes()

  #4 Intention Dialog:
      bvar = StringVar(value=starting_what(loaded_primary_task(load_handoff_state() or {})))

  #5 Plan Order & Greeting:
      place Quick Start and Focus Block at END of open_planning_hub() tools; focus_greeting(True) -> "Ready when you are"

  #6 Goals + Compass Consolidation:
      ALTER TABLE goals ADD if_then, measurement; show read-only Goal summary + ONLY If-Then & Measurement in Your Compass

  #7 + #8 Phase 1 Today's Goals:
      CREATE TABLE IF NOT EXISTS goal_daily_steps (goal_id, entry_date, goals, UNIQUE(goal_id, entry_date))
      goal_id == 0 -> goal_journal (General); goal_id > 0 -> goal_daily_steps (per-goal carry-over)
      persist active_goal_id in HANDOFF_STATE.json and render "🎯 Working on: <goal>" + Goal picker above the 10 steps
  ```


---

## Stage 1 — Optional BYOK Gemini API Client (`gemini-helium`) & Clipboard Screenshot Paste in AI Chat (2026-12-31)
- **Area:** `lyceum/gemini_client.py`, `gemini_brain.py`, `sentinel_personal_development.py`, `docs/SCOPE.md` · **Branch:** `antigravity/gemini-api-client-2026-12-31` · **Guard:** `tests/test_gemini_client.py`, `tests/test_ai_chat_gemini_ui.py`, `tests/test_ai_chat_send_gate.py`, `tests/test_designlaws.py`, `tests/test_ip_terms_gate.py`
- **Proof:** The onboard 3B Ollama specialist (`~1,000`-word budget, text-only) could not inspect screenshots, PDFs, or multi-step budget/insurance math, while cloud API wiring must never break Sentinel's offline-first contract or persist secrets into Git/OneDrive. Separating a stdlib-only payload/validation/error kernel (`lyceum/gemini_client.py`) from an optional `try/except ImportError` `google-genai` adapter (`gemini_brain.py`) enforces `store=False`, reads `GEMINI_API_KEY` live from OS environment variables without storing it, and rejects deprecated models in favor of `gemini-helium`. Wiring an opt-in Row-0 engine picker (default `💻 Local (Offline)`), `🖼 Paste img` + smart `Ctrl+V` clipboard screenshot capture (`PIL.ImageGrab`), image/PDF attachment encoding, and main-thread `after()` reply polling keeps all Batch 14/15 `32 pt OpenDyslexic` contracts intact while delivering multimodal cloud escalation. Verified by 14 new headless + real-Tk tests and full zero-skip `scripts/ci_test_gate.py` (`ran 1521 | failures 0 | errors 0 | skipped 0`); owner live-key walkthrough pending.
- **Pseudocode:**
  ```text
  # Pure stdlib core (lyceum/gemini_client.py)
  function check_status(api_key, sdk_installed, model="gemini-helium"):
      validate model (reject deprecated 1.5/2.0/2.5/3.0/4-argon)
      return GeminiStatus(ready=sdk_installed and bool(strip(api_key)), never store key)

  function build_interaction_payload(prompt, system_text, context_text, history_turns, attachments, model, thinking_level):
      assemble context + last N turns + user prompt (or DEFAULT_MEDIA_PROMPT when media-only)
      input = [image/document base64 blocks..., {"type":"text","text": assembled}] if attachments else assembled
      return {model, input, system_instruction, store: False, generation_config: {thinking_level}}

  # Optional adapter (gemini_brain.py)
  GeminiBrain.ask(...):
      recheck() -> read GEMINI_API_KEY live from os.environ
      client = genai.Client(api_key=key, http_options={"timeout": timeout_ms})
      resp = client.interactions.create(**payload)
      return extract_output_text(resp) or None (sanitized error in last_error)

  # AI Chat shell wiring (sentinel_personal_development.py)
  Row 0: [💻 Local (Offline) | ✦ Gemini Helium] (default Local) + live status
  Row 3: [📎 Attach (docs/PDF/images)] [🖼 Paste img] + removable chip + mode-aware meter
  Row 4: Ctrl+V pastes clipboard image only when no plain text is on clipboard
  _send():
      if local: refuse attached image loudly (keep draft+image); else run Local Specialist unchanged
      if cloud: recheck() -> if unready, post setup guide & keep draft;
                else run worker thread + main-thread parent.after(25, _poll_cloud) to render reply & clear media
  ```

---

## Option A — Multi-Entry `🔑 Keys & Vault` in Track (Windows Credential Manager) & Auto Gemini Key Lookup (2027-01-01)
- **Area:** `lyceum/secret_store.py`, `gemini_brain.py`, `lyceum/gemini_client.py`, `sentinel_personal_development.py` · **Branch:** `antigravity/gemini-api-client-2026-12-31` · **Guard:** `tests/test_secret_store.py`, `tests/test_keys_vault_ui.py`, `tests/test_gemini_client.py`, `tests/test_qa_batch16_campus_ux_2026_12_23.py`
- **Proof:** Storing API keys or personal passwords in `study.db` or `HANDOFF_STATE.json` would expose secrets into OneDrive backups, while requiring PowerShell `setx` added friction for setting `GEMINI_API_KEY`. Building a pure stdlib Windows Credential Manager layer (`lyceum/secret_store.py` via `advapi32.dll` with `CRED_PERSIST_LOCAL_MACHINE` and `SentinelForge:` prefix plus `temp_vault()` test isolation) keeps every secret OS-encrypted on the local Windows profile with zero bytes touching SQLite, OneDrive, or Git. Wiring `resolve_gemini_api_key()` into `gemini_brain.py` and adding a dockable Master–Detail `🔑 Keys & Vault` room in **📊 Track** (1-click `✦ Gemini API Key` slot, multi-entry list, `👁 Show/Hide`, 30s auto-clearing Copy, `🔒 Password Strength` button, wipe on close) lets the owner enter their Gemini API key once and store additional local entries safely. Verified by 9 new headless + real-Tk tests and full zero-skip `scripts/ci_test_gate.py` (`ran 1530 | failures 0 | errors 0 | skipped 0`); owner live Windows walkthrough pending.
- **Pseudocode:**
  ```text
  # lyceum/secret_store.py (stdlib + ctypes advapi32)
  WindowsCredentialBackend(prefix="SentinelForge:"):
      save(entry)       -> CredWriteW(CRED_TYPE_GENERIC, CRED_PERSIST_LOCAL_MACHINE, UTF-8 blob, UserName=account, Comment=note)
      get(name)         -> CredReadW -> SecretEntry (CredFree in finally)
      list_summaries()  -> CredEnumerateW("SentinelForge:*") -> SecretSummary without blobs (CredFree in finally)
      delete(name)      -> CredDeleteW -> bool

  resolve_gemini_api_key(env_value, vault):
      if strip(env_value): return (strip(env_value), "env")
      entry = vault.get("Gemini API Key")
      if entry and strip(entry.secret): return (strip(entry.secret), "vault")
      return ("", "none")

  # sentinel_personal_development.py
  open_track_hub(): add ("🔑 Keys & Vault", self.open_keys_vault, ACCENT_AMBER, ...)
  open_keys_vault():
      Master-Detail room registered with Follow-Me Toolbar ("keys_vault")
      left:  [✦ Gemini API Key] quick slot + [+ New entry] + Listbox(exportselection=False, no secrets shown)
      right: Name, Account, Secret(show="•") + [👁 Show/Hide], Note, [💾 Save], [📋 Copy (30s clear)], [🗑 Delete]
      on save of Gemini API Key -> gbrain.recheck() + refresh live AI Chat status bar
      on close -> wipe all StringVars
  ```
