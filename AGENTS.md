# AGENTS.md — orientation for coding agents

Read this first; it is short on purpose.

1. **Start at the README** — the section "⚑ For the desktop coding
   assistant — start here" is the canonical orientation, and the
   "Cognitive architecture" section is the system's map. The owner's
   standing sentinel rule is [docs/wiki/Sentinel-Game-Rule.md](docs/wiki/Sentinel-Game-Rule.md).
2. **The laws are not optional.** Before writing code, read the skills
   in `.claude/skills/`: `classroom-code` (SDLC stages, pseudocode
   before code, tests before UI), `scope-first` (no code without a
   scope statement), `shop-defect-laws` (breadcrumbs first, full-path
   QA, silent declines are defects, the Tk trap checklist),
   `modern-hci-ux` (university CS/HCI textbooks, Microsoft Fluent 2 /
   Windows App Guidelines, WCAG 2.2 AA, atomic SQLite, clean IP &
   Store readiness), `clinical-science-gate` and `learning-science`
   (no unverified or neuromyth claims — ever).
3. **The records.** Start at the [engineering index](docs/wiki/Engineering-Index.md).
   Use the [Sentinel Change Record skill](.claude/skills/sentinel-change-record/SKILL.md)
   and the [Sentinel Fix Log skill](.claude/skills/sentinel-fix-log/SKILL.md)
   when writing pseudocode first, logging a fix (≤4-sentence proof + permanent
   pseudocode in [Sentinel-Fix-Log.md](docs/wiki/Sentinel-Fix-Log.md)), or
   counting a recurring defect.
   The index links the changelog, blueprint, open punch list, running fix log,
   and defect history.
4. **Tests:** run them through the gate, not the runner:

       scripts/ci_test_gate.py

   **A SKIP IS NOT A PASS.** `unittest` exits 0 on `OK (skipped=N)`, so a
   test that could not run reports as a test that passed. This repository
   shipped a green CI check over thirteen silently skipping tests. The
   gate script fails the build on any skip whose reason is not on a
   written allowlist. If you run the raw runner, read the skip count.

   **USE THE FULL INTERPRETER PATH.** This machine has TWO Python 3.13
   installs. A bare `python` resolves to the Microsoft Store build, which
   has NONE of this project's packages, and your results will silently
   differ from everyone else's:

       %LOCALAPPDATA%\Programs\Python\Python313\python.exe

   Confirm before measuring anything:
   `<interpreter> -c "import fsrs, docx, openpyxl; print('deps OK')"` The suite must be green before any merge; headless tests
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
8. **Which folder is the app.** Four checkouts of this repository exist
   on this machine and only one of them is the one the owner launches:

   | Path | Role |
   | --- | --- |
   | `OneDrive\Sentinel personal development` | **THE LIVE INSTALL** — holds `run_sentinel.bat`; the desktop shortcuts point here |
   | `Desktop\Sentinel personal Development` | clean working copy — contributors work HERE |
   | `source\repos\Sentinel-Grok-Build` | Grok's checkout |
   | `source\repos\Sentinel-Antigravity` | Antigravity's checkout |

   **Contributors must not work in the live install.** An assistant that
   runs out of budget mid-job strands whatever it was doing; strand a temp
   folder, never the app he uses every day. Describe a checkout by its
   BRANCHES (`git branch -v`), not just `git status` — a clean working
   tree can still be hiding two commits on a branch nobody mentioned.

9. **The records you can read, and the one you cannot.** Everything an
   agent needs is in this repository: the [engineering index](docs/wiki/Engineering-Index.md),
   the [punch list](docs/wiki/Shop-Punch-List.md), the
   [work orders](docs/work-orders/), and the triage board under
   `docs/foreman/`. The shop's narrative journal is deliberately NOT here
   — it is private and holds personal content that must never reach a
   public repository. You are not missing anything technical by not having
   it; if a fact matters to the code, it belongs in these files, and if it
   is not in these files, treat it as not yet established.

10. **Trust `scripts/ci_test_gate.py`, not a bare `pytest` count.** Run
    under pytest, `tests/test_rooms_smoke.py` reports **22 skipped**;
    run under unittest — which is what the gate uses — the same file
    reports `Ran 22 tests ... OK`. The 22 real-Tk room tests DO run.
    This is a collection artifact **on this machine, under this
    pytest and this Tk build** -- it was verified here on 2026-12-10 by
    running the file under both runners, and that is the whole of the
    evidence. It is not a general claim about pytest, and nobody should
    repeat it as one. It matters because those 22 are the most valuable
    tests in the suite for any Tk change, and a skip count is exactly
    the signal this shop built a gate to stop trusting.

12. **A test that passes in isolation has proved something about
    isolation.** Run the gate before you believe a new GUI test.
    Thirteen tests written on 2026-12-11 passed under `pytest <file>`
    AND under `unittest` on that same file -- and **three of them
    failed in the full suite**, because they each built their own
    `tk.Tk()` and were second Tcl interpreters by the time they ran.
    `tests/gui_base.py` warns about exactly this in its header; the
    author of those tests had copied a one-class file instead of
    reading it. Take the root from `gui_base._shared_root()` and do not
    destroy it.

13. **An event you cannot deliver is not a test.** Tk does not
    dispatch to an unmapped widget, and `.invoke()` does not care.
    `event_generate("<KeyRelease>")` on the Goals calendar box left the
    flag FALSE; `event_generate("<<ListboxSelect>>")` on the Goals list
    never reached the handler, in six configurations including the real
    study workspace. A gate built on either would have been green
    against unfixed code. Drive a **button** where you can; where you
    cannot, say in the test that the gate is structural and prove it
    fails when the guard is removed. This is also why `_user_typed` is
    now a variable trace and not a key binding (W-03): a flag that only
    one input device can set is a flag no test and no paste can set.

11. **A real-Tk test must measure, not look.** `winfo_y()` is relative
    to a widget's own parent, so it is 0 for anything in a packed
    frame; a window's `winfo_height()` returns the height it was
    *given*, never a clip; and `winfo_children()` returns widgets that
    were never packed. All three produced a gate that passed on the
    broken code. What works: `winfo_reqheight()` against the height in
    `geometry()` for overflow, the widget's own `winfo_height()` for
    starvation, and `winfo_manager()` to ask whether it is on screen at
    all — each after `update_idletasks()`, because Tk defers layout.
