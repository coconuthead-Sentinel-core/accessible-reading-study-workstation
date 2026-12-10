# Work Order Template

One assignment, one branch, one contributor. Copy the block below, fill the
bracketed fields, and paste it to the assistant taking the work. An assignment
that leaves a field blank is not an assignment — it is a guess, and a guess
comes back as a draft nobody can merge.

## The lock

`sentinel_personal_development.py` is a single ~31,700-line module. **Only one
contributor may hold it at a time.** Before issuing a work order that touches
it, confirm no other order against it is open. Concurrent edits to that file
produce conflicts inside Tk closures, where a bad resolution compiles clean and
fails only when the owner clicks.

Work that does not touch the monolith — `lyceum/*`, `tests/*`, `docs/*` — may
run in parallel without a lock.

## The block

```
WORK ORDER <id>

BASE COMMIT
  <sha> on origin/main. Fetch first. Do not start from a stale checkout.

BRANCH
  <assistant>/<short-slug>

DEFECT / BLUEPRINT ID
  <GATE-nn, REQ-xxx-nn, or a one-line statement of the observed wrong behaviour>

OBSERVED BEHAVIOUR
  <what the owner sees happen, in his words where possible>

EXPECTED BEHAVIOUR
  <what should happen instead>

IN SCOPE
  <files and functions you may change>

OUT OF SCOPE
  <files you must not touch. Name them. Silence here is how scope creeps.>

ACCEPTANCE CHECKS
  1. <a check that fails on the current code and passes on yours>
  2. <...>
  Each check must be a test, not a description.

LAWS THIS CHANGE MUST SATISFY
  <list the applicable shop laws; see docs/QA_SWEEP_2026-12-05_GATES.md>

TEST COMMAND
  Use the FULL interpreter path. This machine has TWO Python 3.13
  installs and a bare `python` resolves to the Microsoft Store build,
  which has none of the project's packages. A contributor who runs
  `python` gets a suite that SKIPS instead of failing, and reports a
  pass that is not one. This cost a whole work order on 2026-12-10.

    %LOCALAPPDATA%\Programs\Python\Python313\python.exe -m pytest tests -q

  Confirm the interpreter before measuring anything:
    <interpreter> -c "import fsrs, docx, openpyxl; print('deps OK')"
  If that fails, STOP and report it. Do not install anything.
  Baseline: 13 pre-existing failures in tests/test_srs.py (zone default).
  Any 14th failure is yours.

DATA ISOLATION
  Headless tests need THREE redirects or they write the owner's live data:
    - study_db.STUDY_DB            -> a temp path
    - the legacy-migration gate    -> must not copy the OneDrive database in
    - HANDOFF_STATE_PATH           -> a temp path
  Redirecting STUDY_DB alone is not isolation. See Law 11.

RETURN
  Push the branch to origin and report:
    - branch name and commit sha
    - diff summary (files, insertions, deletions)
    - the exact test command you ran and its full tail
    - anything you could NOT verify, stated plainly
  Do not report a draft as finished. A WIP is fine; say so.
```

## Review gate

The maintainer, not the contributor, decides when work lands. On return the
maintainer:

1. Fetches the branch into a throwaway worktree — never the installed workspace.
2. Reads the whole diff, including docs.
3. Reruns the full suite and compares the failure set to the baseline by
   identity, not by count.
4. For any UI change, opens the real window on Windows and clicks the path.
   Tk layout and lifecycle defects do not appear in tests.
5. Merges, or returns the branch with numbered revisions against the same
   work order.
6. Deletes the remote branch after the merge. An undeleted branch is an open
   assignment, and an open assignment nobody owns is how a queue stalls.
