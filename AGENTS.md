# AGENTS.md — orientation for coding agents

Read this first; it is short on purpose.

1. **Start at the README** — the section "⚑ For the desktop coding
   assistant — start here" is the canonical orientation, and the
   "Cognitive architecture" section is the system's map.
2. **The laws are not optional.** Before writing code, read the skills
   in `.claude/skills/`: `classroom-code` (SDLC stages, pseudocode
   before code, tests before UI), `scope-first` (no code without a
   scope statement), `shop-defect-laws` (breadcrumbs first, full-path
   QA, silent declines are defects, the Tk trap checklist),
   `clinical-science-gate` and `learning-science` (no unverified or
   neuromyth claims — ever).
3. **The records.** Start at the [engineering index](docs/wiki/Engineering-Index.md).
   Use the [Sentinel Change Record skill](.claude/skills/sentinel-change-record/SKILL.md)
   when storing pseudocode, filing a fix, or counting a recurring defect.
   The index links the changelog, blueprint, open punch list, and defect history.
4. **Tests:** `python -m unittest discover -s tests` from the repo
   root. The suite must be green before any merge; headless tests
   isolate the database via `lyceum.db.study_db.temp_study_db()` —
   NEVER touch the live `study.db`.
5. **Mirrors.** GitHub `main` is the source. The live install and both
   local mirrors use the paths in the [development workflow](docs/wiki/Development-Workflow.md#1-the-four-stations-and-the-golden-rule).
   Verify all four revisions after each push.
6. **New features** go through the `/sentinel-sprint` pipeline: pure
   kernel → headless tests green → UI wiring with visible feedback →
   real-screen verification → paperwork → mirror.
7. **Delegated work.** Antigravity works in its own checkout on an
   `antigravity/<assignment>` branch. Codex or Claude reviews the diff
   and test evidence before the maintainer integrates it. Follow the
   [assistant handoff workflow](docs/wiki/Assistant-Collaboration.md).
