# Sentinel Personal Development — Running Fix Log (Pseudocode & Short Proofs)

Permanent GitHub-tracked log strictly for **Sentinel Forge — Personal Development**, governed by [.claude/skills/sentinel-fix-log/SKILL.md](../../.claude/skills/sentinel-fix-log/SKILL.md).

**How any coding assistant uses this file:**
1. Search here first whenever you see a bug in Sentinel Personal Development — if the same bug class was already solved, the exact root cause and reusable pseudocode are right here.
2. Whenever you fix a bug, write your **pseudocode first**, verify the fix through `scripts/ci_test_gate.py` (`0` skips), then append a permanent entry here with a **short proof (at most 4 sentences, one paragraph)** plus its **pseudocode** and push it to GitHub.

---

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
- **Area:** `lyceum/text_norm.py` · **Branch:** `antigravity/qa-batch4-fixlog-urls-speed-2026-12-19` · **Guard:** `tests/test_text_norm.py`, `tests/test_qa_batch4_2026_12_19.py`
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
- **Area:** `lyceum/labels.py`, `sentinel_personal_development.py` · **Branch:** `antigravity/qa-batch4-fixlog-urls-speed-2026-12-19` · **Guard:** `tests/test_qa_batch4_2026_12_19.py`, `tests/test_toolbar_groups.py`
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
