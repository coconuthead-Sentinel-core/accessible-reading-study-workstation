# Sentinel Forge — Personal Development · Engineering Wiki

> Native Windows desktop **reading & personal-development workstation** built
> neurodivergent-first (dyslexia / ADHD / dysgraphia): neural read-aloud with
> follow-along highlighting, offline Whisper voice dictation, a zone-tagged book
> Library, and a tabbed Study/Focus workspace.

**Repository:** [`coconuthead-Sentinel-core/accessible-reading-study-workstation`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation)
**Owner / sole developer / primary user:** Shannon Brian Kelley (*Coconut head*)
**Stable tag:** v1.0.0. Development and maintenance continue on `main`.
**Index reviewed:** 2026-12-10.

---

## Purpose of this wiki

This is the **engineering knowledge base** for the project. It is written to the
standard a university software-engineering course would expect — grounded in
named references (ISO/IEC/IEEE 12207, IEEE SWEBOK, McCabe, Fowler, Bernhardt) —
and it doubles as **session notes for the next coding assistant**. Start
with the [Engineering Change and Defect Index](Engineering-Index.md) for
recent changes, rebuildable pseudocode, regressions, and verification.

## Page index

| Page | What it covers |
| --- | --- |
| [Engineering Change and Defect Index](Engineering-Index.md) | Recent commits, pseudocode, verification, and repeat-defect lookup |
| [Assistant Collaboration](Assistant-Collaboration.md) | Assign a bounded task to Antigravity and review its branch with Codex or Claude |
| [Architecture](Architecture.md) | Functional core / imperative shell; the God-Object reality; layering & threading model |
| [Codebase Map](Codebase-Map.md) | File-by-file tour; the `BookReader` class anatomy; where each subsystem lives |
| [Database Schema](Database-Schema.md) | SQLite schema reference and the atomic `transaction()` primitive |
| [Feature Catalog](Feature-Catalog.md) | Every user-facing feature mapped to the method that implements it |
| [Former Bugs & Regressions](Former-Bugs-and-Regressions.md) | Every notable bug fixed, named with the CS concept behind it, and how it's now guarded |
| [Testing & QA](Testing-and-QA.md) | Current verification evidence, suite commands, and historical QA |
| [SDLC & Process](SDLC-and-Process.md) | Methodology declaration, life-cycle position, exit criteria |
| [Development Workflow](Development-Workflow.md) | The laptop→GitHub sync rule, branching policy, build & release |
| [Glossary of CS Concepts](Glossary-of-CS-Concepts.md) | Plain-language definitions of every concept this codebase uses |
| [Rebuild Blueprint](Rebuild-Blueprint.md) | Disaster-recovery house plans: pseudocode blueprint to reconstruct the whole app in days, not months |
| [Assistant Notes](Assistant-Notes.md) | Assistant-maintained project state, V&V status, TODO, and instruction queue — checked on every README review |
| [Working With The Architect](Working-With-The-Architect.md) | Accessibility-first collaboration guide: how to build for and work with the project owner |
| [Whitepaper Notes](Whitepaper-Notes.md) | Append-only raw material for the portfolio case-study white paper (1-3 sentences per docs update) |
| [Review — M365 Certified](Review-M365Certified.md) | Clinical CS review of the M365 cert books → what integrates (Shannon-entropy strength) with proven pseudocode |
| [Review — Power Automate](Review-PowerAutomate.md) | Clinical CS review of the Power Automate books → what integrates (an ECA rule engine) with proven pseudocode |
| [Review — Copilot At Work](Review-CopilotAtWork.md) | Clinical CS review of the M365 Copilot book → what integrates (a prompt-quality analyzer) with proven pseudocode |
| [Review — Word 2010 book](Review-Word2010Book.md) | Clinical CS review of the Word textbook → what integrates (readability analysis) with proven pseudocode |
| [Review — Excel 365 Bible](Review-Excel365Bible.md) | Clinical CS review of the Excel Bible → what integrates (a formula engine) with proven pseudocode |
| [Review — Improvement Audit](Review-ImprovementAudit.md) | Fact-check of the July 2026 external research audit → citation audit, per-item verdicts, sprint blueprint in pseudocode |
| [Desktop Assistant Handoff](../DESKTOP_ASSISTANT_HANDOFF.md) | July 2026 guardrails and historical sprint queue |
| [Handoff Memo 2026-07-13](../HANDOFF_MEMO_2026-07-13.md) | State-of-the-world accounting: what merged in PR #50 + the six desktop-only open items |
| [Whitepaper Outline](Whitepaper-Outline.md) | Skeletal outline in standard technical-report form — flesh out one section per sitting |
| [Session Notes & Handoff](Session-Notes-and-Handoff.md) | Running log for future sessions; current state and next actions |

## Thirty-second orientation

- **One language, one process.** Python 3.11+ desktop app. The GUI is **Tkinter**
  (standard library). No web server, no cloud — *local-first by design*.
- **Tkinter shell.** `sentinel_personal_development.py` contains the main
  `BookReader` class. See [Architecture](Architecture.md) for the extraction
  of business rules into `lyceum/`.
- **A growing pure core.** Reusable, UI-free, unit-tested logic is being
  extracted into the **`lyceum/`** package (`db`, `metrics`, `text_norm`,
  `dictation_commands`, `reminders`). This is the **functional core**.
- **Data lives in SQLite** (`study.db`) plus Markdown excerpt files with YAML
  front-matter. Schema: [Database Schema](Database-Schema.md).
- **Everything degrades gracefully.** Every optional dependency (Whisper, pypdf,
  Ollama, …) is imported in a `try/except`; if it's missing, that one capability
  switches off and the app still runs.

## Ground truth & sync model

GitHub `main` is the source of truth. The OneDrive live install, the local
laptop Desktop checkout, and the OneDrive Desktop mirror are three
distinct directories. Use [Development Workflow](Development-Workflow.md)
to verify all four commit hashes and check OneDrive upload status separately.
