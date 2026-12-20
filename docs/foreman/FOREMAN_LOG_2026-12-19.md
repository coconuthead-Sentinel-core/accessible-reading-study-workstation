# Shop Foreman Handoff Log — 2026-12-19

**Active Project:** Sentinel Forge — Personal Development (sole active project per 2026-12-15 owner decision)
**Outgoing Foreman:** Falcon (Antigravity)
**Purpose:** Single-page shift handoff so any coding assistant (Antigravity, Claude, Codex, ChatGPT, Grok) stepping into the Shop Foreman role has the exact branch state, numbered Priority-Table diagnostic, breadcrumb trail, and next QA queue in 30 seconds.

---

## 1. Current Verified Baseline

- **Latest branch & stack:** `antigravity/qa-batch7-toolbar-focus-notes-2026-12-19` (built over Batch 6 `b6e2e76` / Nano Banana blueprint `e682c95` → Batch 5 `8ecd431` → Batch 4 `0795571` → Batch 3 `4f413a0` → Batch 2 `1143bf9` → Batch 1 `82f5b64` → Toolbar `e35b5bb`).
- **Live install sync:** `%USERPROFILE%\OneDrive\Sentinel personal development` synced to the same branch, with **5 rock-solid offline Piper `v1.0.0` voice models** under `tts\voices\` (and unstable `en_US-ryan-medium` automatically removed by `scripts/install_tts.ps1`):
  1. `en_US-amy-medium` → `Amy (US Female)`
  2. `en_US-ryan-high` → `Ryan (US Male)` *(replaces unstable `en_US-ryan-medium`)*
  3. `en_US-joe-medium` → `Joe (US Male)`
  4. `en_GB-cori-medium` → `Cori (UK Female)`
  5. `en_GB-alan-medium` → `Alan (UK Male)`
- **CI Test Gate (mandatory runner — never trust bare `pytest` or raw skip counts):**
  - Command (PowerShell, full Python 3.13 path — never bare `python`):
    `%LOCALAPPDATA%\Programs\Python\Python313\python.exe scripts/ci_test_gate.py`
  - Headless isolation note: redirect `$env:USERPROFILE` to a temp folder when running inside a sandbox so tests never touch live `study.db` or OneDrive.
- **Preserved branches (DO NOT DELETE):**
  - `antigravity/reader-sash-lifecycle` (`9110a1a`)
  - `codex/grok-build-goal-carry-feedback` (`eed9af5`)

---

## 2. Priority-Table Diagnostic (`Q37` — Why Only `en_US-ryan-medium` Failed)

*Structured in the owner's numbered + emoji Priority-Table format for quick visual scanning across shifts.*

| Quadrant | ID | Action & Scientific Evidence | Outcome |
| --- | --- | --- | --- |
| 🎯 **1. DO NOW** *(Urgent + Important)* | **1A** | **Upgrade `Ryan` from broken `en_US-ryan-medium` to `en_US-ryan-high` AND add `en_US-joe-medium` (`Joe (US Male)`).** Controlled `piper.exe --debug` proof on the exact failing Batch 4 paragraph: `en_US-ryan-medium` collapsed to **`3.88–5.16 w/s`** even on a clean 17-word sentence with a trailing period (`Amy`, `Cori`, `Alan` all stayed calm at `1.85–2.6 w/s`). Both `en_US-ryan-high` (`2.06–2.82 w/s`, `115 MB`, `v1.0.0` compatible) and `en_US-joe-medium` (`2.09–2.68 w/s`, `60 MB`, `v1.0.0` compatible) held rock-steady pace with zero duration collapse. | **SHIPPED (Batch 5)** |
| 🗓️ **2. SCHEDULE** *(Important, Not Urgent)* | **2B** | **Strip non-speech emojis (`🐢`, `🐇`, `🎯`) inside backtick code spans in `lyceum/text_norm.py`.** Backtick spans like `` `🐢 Slowest` `` bypassed prose emoji stripping and leaked `"turtle"` / `"rabbit"` into `espeak-ng`. | **SHIPPED (Batch 5)** |
| 🤝 **3. DELEGATE** *(Owner Live Ear Check)* | **3C** | **Owner live QA pass on `Ryan (US Male)` (high), `Joe (US Male)`, and symmetrical Main + Study bars.** Listen to the exact failing Batch 4 sentence on both US male voices, then check `🤖 AI Chat` at slot #1 and matched `[⏹ End] [— Minimize]` on both bars. | **QUEUED FOR OWNER UAT** |
| ⏳ **4. DEFER** *(Low Priority / Later Sprint)* | **4D** | **Optional persistent Piper stdin/stdout worker (`Q36`)** for faster `Scope: Word` cadence, plus future Pro Pack diverse cloud voices (African-American male / Latina female via user API key). | **BACKLOG (Parked)** |

---

## 3. Breadcrumb Trail — Fixed & Verified This Session

Full ≤4-sentence proofs and permanent pseudocode live in [Sentinel-Fix-Log.md](../wiki/Sentinel-Fix-Log.md).

| Batch | Commit / Branch | Summary | Regression Suite | Owner Live UAT |
| --- | --- | --- | --- | --- |
| Toolbar | `e35b5bb` | Five-group rounded-card floating toolbar (`Dictate`, `Read`, `Voice`, `Text`, `Actions`), whole-group wrap, undock fix | `tests/test_toolbar_groups.py` | **PASSED** |
| Batch 1 (`Q1`–`Q23`) | `82f5b64` | WCAG `_ink()` fix, non-modal 3-box Session End, Option B Real Archive, Session notes scrollbar + toolbar-Save, read-only mic guard, unified room bar, visible Matrix Focus Timer | `tests/test_qa_batch_2026_12_18.py` | **PASSED** |
| Batch 2 (`Q24`–`Q31`) | `1143bf9` | Piper `v1.0.0` pin + stderr/SAPI fallback, high-contrast City Gates slider thumbs + `N / 10` badges, 7-tab Sentinel naming & brand scrub, `_pulse_button` base-color fix, Plan-owned Priority Table & Weekly Schedule, unified responsive Plan/Treasury/Track cards, Check-In-only home board | `tests/test_qa_batch2_2026_12_18.py` | Study bar & Piper **PASSED**; remaining rooms queued for visual walk |
| Batch 3 (`Q32`–`Q33`) | `4f413a0` | Speech-only Markdown/emoji cleaner (`lyceum/text_norm.py`), Piper-safe sentence splitter `piper_utterances()` (`lyceum/reading.py`), curated US+UK offline Piper pack | `tests/test_qa_batch3_voices_2026_12_18.py` | `Cori`, `Alan`, `Amy` **PASSED 100%** (Teal/Yellow/Indigo, Faster/Normal/Slower) |
| Batch 4 (`Q34`–`Q35`) | `0795571` | Permanent `sentinel-fix-log` skill + `Sentinel-Fix-Log.md`, speech-only Markdown link / URL / Windows path / UUID sanitizer (`Q34`), emoji-aware `widest_display()` Speed dropdown width (`Q35`) | `tests/test_qa_batch4_2026_12_19.py` | **`Q35` PASSED UAT** (live screenshots show zero clipping on `🐢 Slower` / `🐇 Faster`); `Q34` passed on Joe |
| Batch 5 (`Q37`–`Q40`) | `8ecd431` | 5 stable offline voices (`en_US-ryan-high` + `en_US-joe-medium`, retiring `en_US-ryan-medium`), backtick emoji strip, matched `[⏹ End] [— Minimize]` on Main & Study top bars, symmetrical `🤖 AI Chat` slot #1 + ordered Study bar, `_FlowFrame.finalize()` row-clip fix | `tests/test_qa_batch5_2026_12_19.py` | **ALL 5 VOICES PASSED 100%** (`Amy`, `Ryan high`, `Joe`, `Cori`, `Alan` — 3-pass UAT green) |
| Batch 6 (`Q41`, Choice A) | `b6e2e76` (`e682c95` blueprint) | Nano Banana visual pseudocode diagram (`2026-12-19 09:25 AM`), Choice A Study bar (`Open → Library → Review (12) → Prompts`), matched `75×30 px` (`width=9`) `[⏹ End]` / `[— Minimize]` fitting all 11 Study tabs on 1 single row at `1087 px`, `_srs_update_review_badge()` live reflow fix | `tests/test_qa_batch5_2026_12_19.py`, `tests/test_session_front.py` | **PASSED 100%** (live screenshot confirmed 1 row + `Review (12)`); **ALL Text Formats & `A−`/`A+` PASSED 100%** |
| Batch 7 (`Q42`–`Q46`) | `antigravity/qa-batch7-toolbar-focus-notes-2026-12-19` | Preserve backtick-span commas + `×` → `by` (`Q42`), wire 🟢 Add directly to Study Notes & drop leftover grey `+ New` (`Q43`), widen `Format` pill for `OpenDyslexic` (`Q44`), move `Tour`/`Undock` to Row-2 `Toolbar` card (`Q45`), add traveling steady `10 pt` Row-2 `Focus` card & drop redundant Study strip (`Q46`) | `tests/test_qa_batch7_2026_12_19.py`, `tests/test_toolbar_groups.py`, `tests/test_toolbar_layout.py` | **Awaiting owner UAT** |

---

## 4. Remaining Live Owner Visual Checks (No Code Needed Yet)

- **Batch 7 Toolbar & Study Notes (`Q43`–`Q46`):** Airy `OpenDyslexic` in Format pill, Row-2 `Toolbar` (`❓ Tour` + `⇱ Undock`) and traveling `Focus` card behind `Actions`, Study Notes clean header (no `+ New`) with **🟢 Add** opening a fresh note while saving unsaved edits.
- **Remaining Batch 2 Rooms:** **🏰 City Gates** (bright raised sliders + `N / 10`), **🎯 Goals**, **📋 Plan** (standalone Priority Table & Weekly Schedule), **💰 Treasury** (maximized 3-column cards), **📊 Track**.

---

## 5. Owner Collaboration Notes (Standing)

- Owner uses **Journal + offline Microphone** to dictate notes and **Study Notes + Piper Read** to listen back (accessibility profile: ADHD, dyslexia, dysgraphia, dyscalculia — keep responses plain-English, clear emoji landmarks, short sentences, and keep clickable file links in a clean footer so prose reads smoothly aloud).
- Follow `AGENTS.md` + `.claude/skills/sentinel-fix-log/SKILL.md`: pseudocode first, pure kernels + headless tests before UI, `scripts/ci_test_gate.py` (0 skips), ≤4-sentence proof + permanent pseudocode in `Sentinel-Fix-Log.md`, never push directly to `origin/main` (use feature branches + PR), and never commit the owner's Windows username in public docs (`%USERPROFILE%` only).
