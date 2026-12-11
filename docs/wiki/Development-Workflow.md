# Development Workflow

*Checkout paths and provenance reviewed 2026-12-10. This is the operating
manual for changing the code and keeping all copies in sync.*

## 1. The four stations and the golden rule

*Rewritten 2026-11-17 (punch #16) — this section previously described three
copies and named `OneDrive\Desktop\Sentinel-Forge` as the live install. Both
facts were stale. The board-clearing walk found four stations, two of them
out of compliance.*

```
   ┌───────────────────────────────┐
   │  LIVE INSTALL (OneDrive)      │   %USERPROFILE%\OneDrive\Sentinel personal development
   │  what run_sentinel.bat starts │   (the desktop shortcut points here)
   └───────────────┬───────────────┘
                   │ commit + push
                   ▼
   ┌───────────────────────────────┐
   │  GitHub  main  (source of     │   github.com/coconuthead-Sentinel-core/
   │  truth)                       │   accessible-reading-study-workstation
   └───────────────┬───────────────┘
                   │ pull
                   ▼
   ┌───────────────────────────────┐
   │  LAPTOP station (NOT OneDrive)│   %USERPROFILE%\Desktop\Sentinel personal Development
   └───────────────────────────────┘
   ┌───────────────────────────────┐
   │  ONEDRIVE DESKTOP MIRROR      │   %USERPROFILE%\OneDrive\Desktop\Sentinel-Forge
   └───────────────────────────────┘
```

**Repo slug:** `accessible-reading-study-workstation` (renamed 2026-09-03;
older links in the history sections below still carry the former
`sentinel-forge-personal-development` slug and are left as written — the
archive law applies to the record, not to the instructions).

**The laptop Desktop is NOT the OneDrive Desktop.** `%USERPROFILE%\Desktop`
and `%USERPROFILE%\OneDrive\Desktop` are different folders on this machine,
and the project has a checkout in each. The old "laptop and OneDrive are the
same files" shortcut is what let one station drift 109 commits behind
unnoticed. Mirror agreement is an acceptance criterion (`docs/SCOPE.md` §3):
every station reports the same hash, or the breach gets a punch line.

**Verification.** After a successful GitHub fetch or push, check the remote
`refs/heads/main` with `git ls-remote --heads origin main`. Compare it with
`git rev-parse HEAD` in each clean local checkout. Use fast-forward pulls
for clean mirrors. In File Explorer, check the OneDrive status of the
checkout and its changed files separately. A pending upload leaves cloud
backup unverified even when Git hashes agree.

**Golden rule (the project's standing workflow):**
**edit the live install → commit → push to GitHub `main`.** GitHub `main` is the
single source of truth. Never let a feature exist only in an unpushed local copy
— that is how the project once ended up with **7 divergent copies** of the app
file, with the GitHub copy *older* than the running one. *Compare before you
destroy; sync before you walk away.*

## 2. The review workflow — three assistants, one author

*Added 2026-12-11 on the proprietor's standing order. This section is the
process itself, not a description of a past session.*

```
   ┌──────────────────────────────────────────────────────────┐
   │  1. PSEUDOCODE                       Claude               │
   │     Written to the textbook, before any code exists.      │
   │     Named principles, acceptance checks, open questions.  │
   └──────────────────────┬───────────────────────────────────┘
                          │  memo
                          ▼
   ┌──────────────────────────────────────────────────────────┐
   │  2. DESIGN REVIEW                    Grok                 │
   │     Reviews the PSEUDOCODE. Catches design faults while   │
   │     they are still free to fix.                           │
   └──────────────────────┬───────────────────────────────────┘
                          │  corrections resolved on the record
                          ▼
   ┌──────────────────────────────────────────────────────────┐
   │  3. IMPLEMENTATION                   Claude  (ONLY)       │
   │     One sprint. Gate green, then commit and push.         │
   └──────────────────────┬───────────────────────────────────┘
                          │  the complete diff
                          ▼
   ┌──────────────────────────────────────────────────────────┐
   │  4. CODE AUDIT                       ChatGPT / Codex      │
   │     Reviews what was WRITTEN. Hunts bugs introduced by    │
   │     the fix and checks the fix was appropriate.           │
   └──────────────────────────────────────────────────────────┘
```

**Claude is the only assistant that edits files.** Grok reviews before,
ChatGPT reviews after. Neither writes code, and a review is advice, not
an instruction to be applied unread — each correction is verified against
the source before it is accepted, and a correction that is wrong is
answered with evidence.

**Why the order is not negotiable.** The first run of this process
(WO-010, 2026-12-11) put the design in front of Grok before any code was
written, and the review found **six** design faults. Three of them would
have been merged:

| Fault caught in pseudocode | What it would have cost |
| --- | --- |
| A draft check that read "any field" | Unfalsifiable — the calendar box is prefilled and the area badge always carries a label, so it was always true |
| An acceptance check asserting "zero planner rows" | `planner_tasks.day` is `TEXT NOT NULL`, so no row is written either way — the check could not fail |
| A migration keeping the LOWEST rowid | Would have kept the stale row and detached the one the owner actually edited |

The audit side has earned its place the same way: the WO-009 code audit
inserted one fault per test into 28 gates and **nine stayed green**.

**This is IV&V** — Independent Verification and Validation, as
ISO/IEC/IEEE 12207 and IEEE 1012 describe it. The operative property is
not that a reviewer is cleverer. It is that a reviewer is **somewhere
else**, and so does not share the blind spot that produced the work.

## 3. Branching policy

Delegated changes follow the [assistant handoff workflow](Assistant-Collaboration.md).
Antigravity's separate assignment checkout starts from the latest GitHub
`main` and contributes through an assignment branch for review.

| Change type | Policy |
| --- | --- |
| **Docs** (README, wiki, `docs/`) | May go **straight to `main`**. |
| **Risky code** changes | **Branch → pull request → merge.** |
| **Small, safe code** | Commit to `main` with a clear message + a green `unittest`/`py_compile`. |

History shows real PRs (e.g. the dockable-toolbar `feat/dockable-toolbar`
branch). Temporary worktrees (`dashboard-work`) are merged and **removed** when
done — don't leave dangling worktrees (a stale `sentinel-dashboard` worktree
pointer was a known fetch nuisance; prune with `git worktree prune`).

## 4. Commit message style

Observed convention in the log — keep it:

- **Imperative, typed subject:** `feat:`, `fix:`, `docs:`, `chore:`, or a plain
  descriptive line (`DB: add transaction() primitive…`).
- **Body explains the *why* and the failure mode** for bug fixes (see
  [`d92afb3`](https://github.com/coconuthead-Sentinel-core/sentinel-forge-personal-development/commit/d92afb3)
  as the model: symptom → fix → tests → "py_compile clean").
- Co-authored commits append the `Co-Authored-By:` trailer.

## 5. Pre-commit smoke checks (do these every time)

```powershell
# 1. It must at least parse
python -m py_compile sentinel_personal_development.py ai_brain.py

# 2. The core logic must stay green
python -m unittest discover -s tests

# 3. Then commit + push
git add -A
git commit -m "fix: <what and why>"
git push origin main
```

`py_compile` is the **floor** (a syntax error must never reach `main` — see
[bug #7](Former-Bugs-and-Regressions.md#7-syntax-error-in-a-forelse-construct));
a green `unittest` run is required before merging. For UI changes, run the
Windows walkthrough too. File the result using the
[Sentinel Change Record skill](../../.claude/skills/sentinel-change-record/SKILL.md).

## 6. Running the app

```powershell
py -3 -m pip install -r requirements.txt      # optional deps
py -3 sentinel_personal_development.py          # or double-click run_sentinel.bat
```

`run_sentinel.bat` launches with **no console window**; `run_sentinel_debug.bat`
keeps a console for tracebacks. The app also writes `voice_debug.log` for the
TTS/STT path.

## 7. Building a standalone `.exe`

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_exe.ps1        # full
powershell -ExecutionPolicy Bypass -File scripts\build_exe.ps1 -NoTTS # smaller, SAPI5 fallback
```

- Output: `dist\Sentinel-Forge\Sentinel-Forge.exe` + `_internal\` runtime.
- **One-folder build on purpose:** fast cold-start, and the ~60 MB Piper voice
  model isn't re-extracted to `%TEMP%` on every launch. Ship the whole
  `dist\Sentinel-Forge\` folder.
- Spec file: `Sentinel-Forge.spec`.

## 8. GitHub repository hygiene (2026 classroom expectations)

A reviewer in 2026 expects a public repo to have these. Current status:

| Item | Status | Action |
| --- | --- | --- |
| README with build + architecture | ✅ | Present |
| Engineering/SDLC doc | ✅ | `docs/SDLC_STATUS.md` |
| **Wiki / knowledge base** | ✅ (this) | Keep updated as session notes |
| MIT `LICENSE` | ✅ | Present |
| `.gitignore` / `.gitattributes` | ✅ | Present |
| **Version tag** (`v0.9-rc1`) | ❌ | Tag the release candidate |
| **`CHANGELOG.md`** | ❌ | Start one (Keep a Changelog format) |
| **CI** (GitHub Actions running `unittest`) | ❌ | Add a workflow: `py_compile` + `unittest` on push/PR |
| Issue/PR templates | ❌ | Optional but expected for collaboration |
| Branch protection on `main` | ❌ | Optional for a solo repo; expected on teams |

**Recommended next process steps:** tag `v0.9-rc1`, add `CHANGELOG.md`, and add a
minimal GitHub Actions workflow so every push proves the suite is green. These
three close most of the "2026 classroom" gaps.
