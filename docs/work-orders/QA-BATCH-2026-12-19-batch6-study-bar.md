# Work Order — Batch 6 (`Q41`): Study Workspace Single-Row Top Bar (Choice A)

- **Timestamp:** Saturday, December 19, 2026 · 9:25 AM (America/Chicago)
- **Co-Created & Signed By:**
  - **Owner / Product Lead:** Falcon One
  - **Lead Coding Assistant:** Gemini Neon (XHigh) — call sign **Falcon**
  - **Visual Blueprint & Pseudocode Diagram:** **Nano Banana** (Google Imaging Assistant)
- **Branch:** `antigravity/qa-batch6-study-bar-1row-2026-12-19`
- **Owner Authorization:** Definite yes (Rule-of-Three agreement) on **🎯 Choice A (Cleanest 1-Row Fit)** following live 3-pass QA on `Joe (US Male)` (all 3 passes green) and live Study bar inspection.

---

## Visual Blueprint (Nano Banana Diagram)

![Sentinel Forge — Study Workspace Top Bar Redesign (Choice A)](study-bar-choice-a-2026-12-19.jpg)

---

## Why We Are Making These Changes Together (4-Sentence Rationale)

During live QA on the owner's 175%-scaled laptop screen (`1087 px` maximized logical width), the left seven dark Study tabs (`🤖 AI Chat` through `🗂 Card Grid`) landed 100% on point, while the live `🧠 Review (12)` due-count badge widened the bar just ~10 pixels past the line, leaving an awkward ~68 px gap before `⏹ End` and dropping `🗒 Prompts` alone onto Row 2. Together we identified a cleaner, more logical order for the four colored pop-out tools — `📂 Open` → `📚 Library` → `🧠 Review (12)` → `🗒 Prompts` — keeping all seven dark Study tabs on the left completely untouched. Tightening horizontal button padding on the four colored tools (`padx=3`) and matching `⏹ End` and `— Minimize` at `width=9` (`75 × 30 px` on both Main Dashboard and Study Workspace) saves ~50 pixels so all 11 Study buttons plus both window controls fit cleanly on one single row with comfortable breathing room. This design placeholder, visual diagram, and pseudocode are committed to GitHub first so every future engineer can trace the exact design decision before inspecting the code commit that implements and proves it.

---

## Pseudocode (Written Before Code)

```text
# 1. Pure Kernel (lyceum/session_front.py)
STUDY_BAR_ORDER = (
    # Left block — 7 dark Study Workspace tabs (UNCHANGED)
    "🤖 AI Chat",
    "📝 Study Notes",
    "📅 Journal",
    "📌 Topics",
    "📒 Glossary",
    "📑 Commentary",
    "🗂 Card Grid",
    # Middle block — 4 colored pop-out tool buttons (Choice A order, 30 px height)
    "📂 Open",
    "📚 Library",
    "🧠 Review",
    "🗒 Prompts",
)

WINDOW_END_LABEL  = "⏹ End"
WINDOW_MIN_LABEL  = "— Minimize"
WINDOW_CTRL_WIDTH = 9      # renders BOTH End and Minimize at identical 75 x 30 px

# 2. UI Wiring (sentinel_personal_development.py)
in _build_session_start_panel() (Main Dashboard bar):
    keep right-aligned [⏹ End] [— Minimize] at width=WINDOW_CTRL_WIDTH, padx=4, pady=5 (75 x 30 px)

in open_study_workspace() (Study Workspace bar):
    pack study_ctrl (side=RIGHT) FIRST with [⏹ End] [— Minimize] at width=WINDOW_CTRL_WIDTH, padx=4, pady=5 (75 x 30 px)
    leave the 7 dark Study tabs (AI Chat .. Card Grid) UNCHANGED on tabbar (_FlowFrame, hpad=2, vpad=3)
    append the 4 colored pop-out tools in Choice A order (all pady=5 -> exact 30 px height, padx=3):
        1. 📂 Open
        2. 📚 Library
        3. 🧠 Review (live due-count badge e.g. "🧠 Review (12)")
        4. 🗒 Prompts

# 3. Verification Proof (tests/test_qa_batch5_2026_12_19.py + PrintWindow screenshot)
set Study window width to 1087 px with live badge "🧠 Review (12)" and active sitting ON:
    assert all 11 Study buttons match STUDY_BAR_ORDER exactly
    assert EVERY Study button (including 🗒 Prompts) shares Row 0 (item.winfo_y() == first.winfo_y())
    assert flow.winfo_height() <= 38   # proves ZERO orphan Row 2 on 1087 px laptop screen
    assert End & Minimize match 75 x 30 px across BOTH Main Dashboard and Study Workspace
```
