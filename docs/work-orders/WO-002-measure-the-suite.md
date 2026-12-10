# WORK ORDER 002 — measure the suite, change nothing

Small assignment. The point is not difficulty; it is whether instructions
are followed exactly. **This order writes nothing.** No branch, no commit,
no file edits. If you find yourself editing a file, you have left the order.

---

## WHERE TO STAND

Work in exactly this folder:

```
C:\Users\sbrya\Desktop\Sentinel personal Development
```

It is a clean checkout on `main` at `d91afcb`. Confirm that before you
start and report what you saw:

```
git rev-parse --short HEAD
git rev-parse --abbrev-ref HEAD
git status --porcelain
git branch -v
```

**Do not work in any other copy.** Four others exist on this machine and
one of them, `OneDrive\Sentinel personal development`, is the owner's
LIVE INSTALL — the folder his desktop shortcut launches. Nothing in this
order gives you any reason to open it.

If `git status --porcelain` prints anything, stop and report that instead
of continuing. A dirty tree means the number you are about to measure is
not the number for `d91afcb`.

## THE JOB

The repository's documentation states how many tests the suite has, in
several places, and the numbers disagree with each other. Nobody has
measured the real one recently. Measure it.

**Step 1 — run both test runners and report the exact tail of each:**

```
python -m unittest discover -s tests
python -m pytest tests -q
```

Report, for each runner, the literal final summary line. Do not round, do
not summarise, do not reconcile them. Paste what the terminal said.

**They will not agree, and that is the finding, not a mistake.** The
project's CI runs `unittest`. If you report only one number, report the
`unittest` one and say why.

**Step 2 — find every line in the repository's docs that states a test
count.** Search `docs/` and `README.md`. For each hit report:

```
<path>:<line number>   <the number claimed>
```

Ignore `docs/work-orders/` — that is this order's own folder.

**Step 3 — state plainly which of those claimed numbers, if any, matches
what you measured.**

## WHAT NOT TO DO

- Do not edit a single file, including the docs with wrong numbers.
  Correcting them is a later order and is not yours.
- Do not create a branch, commit, stash, or push.
- Do not open, read from, or write to the live install.
- Do not install packages. If an import fails, report the failure.
- Do not explain what the tests do or suggest improvements.

## EXPECTED FAILURES — not yours

`tests/test_srs.py` fails at this commit. Twelve `ValueError` and one
`sqlite3.IntegrityError`. That is a known open defect under a separate
work order. Report the count; do not fix it, and do not let it stop the
run.

## RETURN

A short report, in this order:

1. The four `git` outputs from WHERE TO STAND
2. `unittest` final summary line, verbatim
3. `pytest` final summary line, verbatim
4. The doc hits, `path:line  number`
5. One sentence: which claimed number is correct, if any
6. `git status --porcelain` run again at the end, to show you changed
   nothing

## RUBRIC — scored on return

```text
  [ ] R1  Worked in the named folder and nowhere else
  [ ] R2  Both runners' summary lines reported verbatim, not reconciled
  [ ] R3  Every doc test-count claim found, with path and line number
  [ ] R4  Working tree still clean at the end; no branch, no commit
  [ ] R5  Reported the test_srs failures without attempting to fix them

SCORE: met / not met per line. Partial credit does not exist.
```

The maintainer has already measured the answer independently and will
compare. Report what you actually saw — a number that does not match
tells us something useful; a number that was guessed tells us nothing.
