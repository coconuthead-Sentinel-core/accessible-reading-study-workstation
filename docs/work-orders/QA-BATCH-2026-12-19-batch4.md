# Work Order — Batch 4: Fix Log Skill, URL/Link Speech Sanitizer (`Q34`), & Speed Pill Sizing (`Q35`)

- **Date:** 2026-12-19
- **Branch:** `antigravity/qa-batch4-fixlog-urls-speed-2026-12-19` (branched from `81596a5`)
- **Owner authorization:** Explicit go-ahead to write pseudocode first, add a repo skill enforcing pseudocode-first + short 4-sentence fix proofs in a permanent GitHub running fix log for Sentinel Personal Development, and implement Batch 4 (`Q34` + `Q35`).
- **Scope:**
  1. Repo skill `.claude/skills/sentinel-fix-log/SKILL.md` + permanent running log `docs/wiki/Sentinel-Fix-Log.md` (linked from `AGENTS.md` and `docs/wiki/Engineering-Index.md`).
  2. `Q34`: Sanitize Markdown links, `file:///` / `https://` URLs, Windows drive paths, and long UUIDs/hex IDs in `lyceum/text_norm.py` so Piper (`Ryan` and all voices) never re-enters "running water" on pasted links.
  3. `Q35`: Size the floating toolbar's `Speed` dropdown pill from `lyceum.labels.widest_display()` so `🐇 Faster`, `🐢 Slower`, and `🐢 Slowest` never clip under the chevron while preserving the 2-row layout at `1097 px`.

---

## Pseudocode

### 1. Speech-Only Link, URL, Path, & UUID Sanitizer (`Q34`, `lyceum/text_norm.py`)
```text
function _clean_link_label(label):
    text = strip(label)
    if text looks like a filename (ends in .md, .py, .txt, .json, .html, .bat, .ps1):
        drop file extension
        replace "_" and digit-separating "-" with spaces
    return text or "link"

function _strip_links_and_urls(prose):
    replace markdown links [label](url_or_path) -> _clean_link_label(label)
    replace bare file:///... (keeping trailing sentence punctuation) -> "file link" + punctuation
    replace bare https?://... or www.... (keeping trailing punctuation) -> "web link" + punctuation
    replace bare Windows drive paths (e.g. C:\dir\file, keeping trailing punctuation) -> "file path" + punctuation
    replace standalone 36-char UUIDs -> "id"
    replace bare 12+ char hex hashes -> "id"
    return prose

# Called at the start of _strip_markdown_and_symbols() on prose segments ONLY.
# Backtick `code spans` remain atomic and untouched; on-screen text is NEVER modified.
```

### 2. Emoji-Aware Display Width & Speed Pill Sizing (`Q35`, `lyceum/labels.py` + `sentinel_personal_development.py`)
```text
function display_width(text):
    total = 0
    for ch in str(text):
        if ch in (U+FE0E, U+FE0F, U+200D): continue   # zero-width presentation/joiner
        if ord(ch) >= 0x2600: total += 2               # wide emoji/symbol cell
        else: total += 1
    return total

function widest_display(labels):
    return max(display_width(x) for x in labels, default=0)

# In _build_floating_toolbar_widgets():
_speed_w = max(10, _labels.widest_display(self.READ_SPEEDS.keys()) + 1)
_ftb_sp = self._ftb_labeled_picker(voice_row, "Speed", self.read_speed_var,
                                   tuple(self.READ_SPEEDS.keys()), _speed_w, ...)
```

---

## Verification Plan
1. Headless unit tests in `tests/test_text_norm.py` and `tests/test_labels.py` (or `tests/test_qa_batch4_2026_12_19.py`).
2. Real-Tk pixel measurement gate in `tests/test_qa_batch4_2026_12_19.py`: measure `tkfont.Font(family="Segoe UI", size=9).measure(label)` against `_ftb_sp.winfo_width()` for every speed option (`🐢 Slowest`, `🐢 Slower`, `Normal`, `🐇 Faster`) AND confirm `test_toolbar_groups.py` still passes 2-row fit at `1097 px` and 3-row fit at `760 px`.
3. Live `PrintWindow` screenshot of the floating toolbar set to `🐢 Slowest` and `🐇 Faster` to visually verify zero clipping.
4. Live `piper.exe` WAV + speech-rate check on **`en_US-ryan-medium`** (at both `Slower` `1.25` and `Normal` `1.0`) using the exact failing sentence Shannon reported!
5. Full `scripts/ci_test_gate.py` (`0` failures, `0` errors, `0` skipped), commit, push to GitHub, and sync live OneDrive install.
