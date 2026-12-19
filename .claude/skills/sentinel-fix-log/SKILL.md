---
name: sentinel-fix-log
description: Sentinel Personal Development bug-fix discipline — write pseudocode BEFORE any code, log every verified fix permanently in docs/wiki/Sentinel-Fix-Log.md with a short proof (at most 4 sentences / one paragraph) plus its pseudocode, verify via scripts/ci_test_gate.py, and push to GitHub so any future coding assistant has the exact solution on hand.
---

# Sentinel Fix Log — Pseudocode First, Short Proof, Permanent Trail

Standing skill strictly for **Sentinel Personal Development** (ordered by the owner 2026-12-19). Every coding assistant working on this codebase — whether Antigravity, Claude, Codex, ChatGPT, or Grok — must follow this loop whenever fixing a bug.

## Before you write a single line of code

1. **Check the running log first.** Search [Sentinel-Fix-Log.md](../../../docs/wiki/Sentinel-Fix-Log.md) (and [Shop-Punch-List.md](../../../docs/wiki/Shop-Punch-List.md)) for the symptom or affected module. If a similar bug was solved before, reuse its proven pattern instead of guessing.
2. **Write the pseudocode FIRST.** Draft clear, language-neutral pseudocode describing inputs, edge cases, guards, and outputs *before* editing any `.py` or `.ps1` file. Store it in the batch work order and carry it permanently into [Sentinel-Fix-Log.md](../../../docs/wiki/Sentinel-Fix-Log.md).

## Before you commit and push to GitHub

3. **Implement pure core + tests first, then wire the UI.** Run the full gate with the Python 3.13 path from `AGENTS.md`:
   `%LOCALAPPDATA%\Programs\Python\Python313\python.exe scripts/ci_test_gate.py`
   Confirm `failures 0 | errors 0 | skipped 0` and verify UI/audio fixes on real output.
4. **Append one permanent entry to [Sentinel-Fix-Log.md](../../../docs/wiki/Sentinel-Fix-Log.md)** using the exact template below, then commit and push to GitHub (never commit personal Windows account names — use `%USERPROFILE%`):

```markdown
## <Bug ID> — <Plain-English Title> (<YYYY-MM-DD>)
- **Area:** `<module / screen>` · **Commit:** `<hash>` · **Guard:** `<test file>`
- **Proof (≤ 4 sentences):** <One short paragraph — at most four clear sentences — explaining what broke, why the root cause happened, why this exact code change fixes it, and how it was verified.>
- **Pseudocode:**
  ```text
  <Reusable step-by-step logic any future assistant can apply or rebuild>
  ```
```

## Rules

- **Scope strictly to Sentinel Personal Development.** Do not log unrelated projects here.
- **Keep every proof to 4 sentences max (one short paragraph).** Plain English, neurodivergent-friendly, zero fluff.
- **Never skip the pseudocode.** Prose explains *why*; pseudocode preserves *how* cleanly across models and sessions.
