# Shop Foreman Handoff Log — 2026-12-19

**Active Project:** Sentinel Forge — Personal Development (sole active project per 2026-12-15 owner decision)
**Outgoing Foreman:** Falcon (Antigravity)
**Purpose:** Single-page shift handoff so any coding assistant (Antigravity, Claude, Codex, ChatGPT, Grok) stepping into the Shop Foreman role has the exact branch state, verified wins, breadcrumb trail, and next QA batch queue in 30 seconds.

---

## 1. Current Verified Baseline

- **Latest branch & commit:** `antigravity/qa-batch3-voices-speech-2026-12-18` (latest code commit `4f413a0`, cumulative over toolbar redesign `e35b5bb` → Batch 1 `82f5b64` → Batch 2 `1143bf9` → Batch 3 `4f413a0`).
- **Live install sync:** `%USERPROFILE%\OneDrive\Sentinel personal development` is clean and checked out on the exact same branch, with all 4 offline Piper `v1.0.0` voice models installed under `tts\voices\`:
  - `en_US-amy-medium` → `Amy (US Female)`
  - `en_US-ryan-medium` → `Ryan (US Male)`
  - `en_GB-cori-medium` → `Cori (UK Female)`
  - `en_GB-alan-medium` → `Alan (UK Male)`
- **CI Test Gate (mandatory runner — never trust bare `pytest` or raw skip counts):**
  - Command (PowerShell, full Python 3.13 path — never bare `python`):
    `%LOCALAPPDATA%\Programs\Python\Python313\python.exe scripts/ci_test_gate.py`
  - Last full gate result at `4f413a0`: **`ran 1398 | failures 0 | errors 0 | skipped 0`**.
  - Headless isolation note: redirect `$env:USERPROFILE` to a temp folder when running inside a sandbox so tests never touch live `study.db` or OneDrive.
- **Preserved branches (DO NOT DELETE):**
  - `antigravity/reader-sash-lifecycle` (`9110a1a`)
  - `codex/grok-build-goal-carry-feedback` (`eed9af5`)

---

## 2. Breadcrumb Trail — Fixed & Verified This Session

Full technical root causes and regression guards are recorded in [Former-Bugs-and-Regressions.md](../wiki/Former-Bugs-and-Regressions.md#2026-12-18--2026-12-19--session-breadcrumb-trail-toolbar-rooms--piper-voices).

| Batch | Commit | Summary | Regression Suite | Owner Live UAT |
| --- | --- | --- | --- | --- |
| Toolbar | `e35b5bb` | Five-group rounded-card floating toolbar (`Dictate`, `Read`, `Voice`, `Text`, `Actions`), whole-group wrap, undock fix | `tests/test_toolbar_groups.py` | **PASSED** |
| Batch 1 (`Q1`–`Q23`) | `82f5b64` | WCAG `_ink()` fix, non-modal 3-box Session End, Option B Real Archive, Session notes scrollbar + toolbar-Save, read-only mic guard, unified room bar, visible Matrix Focus Timer | `tests/test_qa_batch_2026_12_18.py` | **PASSED** |
| Batch 2 (`Q24`–`Q31`) | `1143bf9` | Piper `v1.0.0` pin + stderr/SAPI fallback, high-contrast City Gates slider thumbs + `N / 10` badges, 7-tab Sentinel naming & brand scrub, `_pulse_button` base-color fix, Plan-owned Priority Table & Weekly Schedule (removed `Begin Session ▶` & Study tabs), unified responsive Plan/Treasury/Track cards, Check-In-only home board | `tests/test_qa_batch2_2026_12_18.py` | Study bar & Piper **PASSED**; remaining rooms queued for owner visual walk |
| Batch 3 (`Q32`–`Q33`) | `4f413a0` | Speech-only Markdown/emoji cleaner (`lyceum/text_norm.py`), Piper-safe sentence splitter `piper_utterances()` (`lyceum/reading.py`), curated 4-voice US+UK offline Piper pack (`lyceum/tts_voices.py`) | `tests/test_qa_batch3_voices_2026_12_18.py` | `Cori`, `Alan`, `Amy` **PASSED 100%** (Teal/Yellow/Indigo, Faster/Normal/Slower); `Ryan` passed prose, isolated `Q34` on raw URLs |

---

## 3. Open Queue — Batch 4 (Red-Plum Punch Board)

Tracked on [Shop-Punch-List.md](../wiki/Shop-Punch-List.md#december-19-2026--batch-4-qa-intake-next-batch). **Wait for owner scope/go-ahead before coding.**

1. **`Q34` (HIGH — Raw Markdown links & spaceless URLs/UUIDs re-trigger Ryan "running water"):**
   - **Exact live reproducer:** `[qa_walk_2026-12-18.md](file:///.../718c1302-a824-412c-9b12-6ac5af2ad811/qa_walk_2026-12-18.md)` inside `Study Notes`.
   - **Why:** `lyceum/text_norm.py` does not strip Markdown link targets or raw `file:///` / `https://` URLs yet. A 100+ char spaceless UUID path cannot split cleanly at spaces, feeding hundreds of character-by-character phonemes into one VITS call.
   - **Fix plan:** In `_strip_markdown_and_symbols()`, convert `[label](url)` → readable `label` (replacing `_` with spaces in filenames for smooth speech, never changing on-screen text), replace bare `https?://\S+` → `"web link"` and `file:///\S+` → `"file link"`, and shorten standalone UUIDs/long hex hashes so Piper never reads 36-character hex strings aloud. Add live `piper.exe` rate proof on that exact reproducer sentence!
2. **`Q35` (MEDIUM — 🔴 Red-plum clipped control — Speed dropdown clips `🐇 Faste▾` / `🐢 Slowe▾`):**
   - **Why:** Wide turtle/rabbit emoji + label exceeds the current `Speed` pill width in `_build_floating_toolbar_widgets`.
   - **Fix plan:** Widen the `Speed` dropdown pill by ~3 character cells (or measure `🐢 Slowest` via `_labels.widest` + emoji buffer) and add a real-Tk visual width test.
3. **`Q36` (LOW / BACKLOG — Word-by-word Piper latency):**
   - Spawning `piper.exe` once per word in `Scope: Word` adds ~0.65 s load delay per word. Candidate for persistent stdin/stdout Piper worker in a later pass.

---

## 4. Remaining Live Owner Visual Checks (No Code Needed Yet)

After the owner finishes his break and tests **Batch 4** (once authorized) or continues walking rooms, the remaining Batch 2 screens awaiting live owner eyes are:
- **Check-In** (Purpose + Scoreboard inside Tab 1 only, no green `Begin Session ▶`)
- **🏰 City Gates** (bright raised slider handles + `N / 10` badges, full screen below tabs)
- **🎯 Goals** (full screen below tabs + new-goal carry into standalone Priority Table)
- **📋 Plan** (unified cards + standalone `🎯 Priority Table` & `🗓 Weekly Schedule`)
- **💰 Treasury** (maximized full-width 3-column bordered cards)
- **📊 Track** (unified cards, brand-scrubbed copy, zero stuck purple tab)

---

## 5. Owner Collaboration Notes (Standing)

- Owner uses **Journal + offline Microphone** to dictate notes and **Study Notes + Piper Read** to listen back (neurodivergent accessibility profile: ADHD, dyslexia, dysgraphia, dyscalculia — keep responses plain-English, structured with clear emoji landmarks, short sentences, and avoid raw URLs in prose paragraphs that get pasted for listening).
- Follow `AGENTS.md`: scope & pseudocode first, pure kernels + headless tests before UI, `scripts/ci_test_gate.py` (0 skips) before any commit/push, never push directly to `origin/main` (use feature branches + PR), and never commit the owner's Windows username in public docs (`%USERPROFILE%` only).
