# WORK ORDER 001 — restore the CI gate

Issued by the maintainer. One assignment, one branch, one contributor.
Read the whole order before you touch a file. The OUT OF SCOPE section is
not advice; it is the part of this order most likely to be violated.

---

## BASE COMMIT

`d91afcb` on `origin/main`. Fetch first:

```
git fetch origin
git switch --detach origin/main
git switch -c <your-name>/srs-zone-default
```

Do not start from a stale checkout. Do not start from another branch.

## BRANCH

`<your-name>/srs-zone-default`

## DEFECT

The repository's automated quality gate (`.github/workflows/ci.yml`) is
failing, and has been failing for long enough that it stopped carrying
information. It runs on every push and every pull request to `main`, so
every review since the break has been performed against a red build.

Reproduce it with the exact command CI runs:

```
python -m unittest tests.test_srs
```

Observed:

```
Ran 15 tests in 13.6s
FAILED (errors=13)
ValueError: zone must be one of ('LIGHT', 'MEDIUM', 'HEAVY')
```

## ROOT CAUSE — already traced; do not re-diagnose

Change QA-19 (`lyceum/zones.py`) renamed the cognitive-load tiers from
the colour words `GREEN` / `YELLOW` / `RED` to `LIGHT` / `MEDIUM` /
`HEAVY`. The reason is documented in that module's docstring: `GREEN`
meant the HARDEST material, while the Priority Matrix in the same
application used green for *Do Now*. One vocabulary was reading as two.

The rename updated the validator. It did not update one default
argument:

```
lyceum/srs.py:175        zone: str = "GREEN", ...
lyceum/srs.py:181-182    if zone not in _VALID_ZONES:
                             raise ValueError(...)
```

So every call to `add_card` that does not pass `zone` explicitly hands
the stale default straight into the new validator and raises. That accounts for TWELVE of the thirteen.

**CORRECTION, filed 2026-12-10 after the contributor's diagnosis.** This
order originally claimed all 13 were one defect. They are 12 and 1. The
thirteenth, `test_round_trip`, fails with `sqlite3.IntegrityError`, not
`ValueError`: the test fixture builds its database with the raw
`STUDY_SCHEMA`, which still declares the pre-QA-19
`CHECK (zone IN ('GREEN','YELLOW','RED'))`. The migration lives in
`init_study_db()`, so applying the schema text alone produces an
obsolete table and any explicit `MEDIUM` violates it. The maintainer
had the `IntegrityError` in his own test output and misfiled it with the
twelve. Recorded here rather than quietly edited, because a work order
that states a false baseline is the 'paperwork drifted from reality'
red-plum class, and the correction is the evidence.

This is an **incomplete cross-cutting rename**. On this shop's
defect-class board that class is already 🔴 red plum, with the standing
finding that *hand-applied sweeps always miss one.* Expect that to be
true of your own work on this order.

## THE FIX

The canonical default already exists and is already the correct value:

```
lyceum/zones.py:        DEFAULT = "HEAVY"
```

It carries a deliberate comment explaining that `HEAVY` preserves the old
behaviour exactly, and that whether "hardest" is a sane default is the
owner's decision and not a rename's business.

**Therefore: `srs.py` must reference `zones.DEFAULT`. It must not contain
a tier string literal of any kind.** A second literal — even the correct
one — recreates the exact condition that produced this defect, and the
next rename breaks it again.

Do not change the value. Do not change what `DEFAULT` is. If you believe
`HEAVY` is the wrong default, say so in your return report and leave it
alone; that is a decision for the owner, not this work order.

## IN SCOPE

- `lyceum/srs.py` — the default argument, and the import needed to reach
  `zones.DEFAULT`.
- `tests/` — new tests per the acceptance checks below.

Nothing else.

## OUT OF SCOPE — read this twice

The string `"GREEN"` appears elsewhere in this repository and **every
other occurrence is correct**. These are separate enumerations in
separate domains that happen to share an English word. Changing them
would be a far worse defect than the one you are fixing, and it would
pass review only if the reviewer were asleep:

| File | Why it stays |
|---|---|
| `lyceum/bills.py` | `GREEN`/`RED` are **bill payment states** (autopay / overdue). Unrelated to load tiers. |
| `lyceum/streaks.py` | `GREEN`/`RED` are **habit streak states** (done today / two lapses). Unrelated to load tiers. |
| `lyceum/zones.py` — `LEGACY` map | Intentional and permanent. A sidecar file on disk may say `GREEN` for years; a tier the app cannot read is a book it cannot file. |
| `sentinel_personal_development.py` — Priority Matrix | `"YELLOW"` there is an Eisenhower quadrant colour. This is the *other* vocabulary QA-19 was separating from. |
| `lyceum/db/study_db.py` lines 800-801 | A real latent defect — the `CREATE TABLE` for a **fresh** database still emits the old vocabulary, and is self-healed by the migration at lines 1285+. **Filed separately as its own punch item. Not yours. Do not bundle it.** |

`sentinel_personal_development.py` is a single ~31,700-line module under
maintainer lock. **You may not edit it under this work order.**

## ACCEPTANCE CHECKS

Each must be a test that fails on `origin/main` and passes on your
branch. A description is not a check.

1. `add_card` called with **no** `zone` argument succeeds, and the stored
   card's zone is a member of `zones.TIERS`.
2. The default `srs.add_card` uses is **identical to `zones.DEFAULT`** —
   asserted by comparison against the constant, not against a literal.
   This is the test that fails if someone pastes `"HEAVY"` in instead of
   importing it.
3. `add_card` with an explicit valid tier (`LIGHT`, `MEDIUM`, `HEAVY`)
   still succeeds; with an invalid tier it still raises `ValueError`. The
   validator's behaviour must be unchanged.
4. A **brand-new** database, created from scratch in a temp path, accepts
   a default-zone card. This check exists because the schema's own
   `CREATE TABLE` still carries the old vocabulary, and it proves the
   migration actually rescues a fresh database rather than merely
   appearing to.
5. `grep` for tier literals in `lyceum/srs.py` returns nothing — a static
   gate, as this shop requires of every cross-cutting sweep. Write it as
   a test, not as a note.

## LAWS THIS CHANGE MUST SATISFY

- **Every cross-cutting sweep ends with a static gate.** Check 5 is that
  gate. Without it this order is not complete, because the next rename
  will walk into the same hole.
- **A guard that names one path must name every path to the same data**
  (Law 11). The validator and the default are two paths to one
  vocabulary. After this change there must be exactly one.
- **Honest reporting.** If a check cannot be written, say which and why.
  Do not report a draft as finished.

## TEST COMMAND — run BOTH

```
python -m unittest discover -s tests          # what CI actually runs
python -m pytest tests -q                     # the fuller signal
```

Running only `pytest` is insufficient: CI invokes `unittest`, and the two
do not collect identically. A change that is green under `pytest` and red
under `unittest` has not fixed this defect.

**Baseline before your change:** 13 errors in `tests/test_srs.py` — twelve
`ValueError`, one `sqlite3.IntegrityError` (see the correction above). **Expected after:** zero. Any *other* failure
is yours and must be reported.

## DATA ISOLATION — mandatory

Headless tests need THREE redirects or they write the owner's live
personal data:

- `study_db.STUDY_DB` → a temp path
- the legacy-migration gate → must not copy the OneDrive database in
- `HANDOFF_STATE_PATH` → a temp path

Redirecting `STUDY_DB` alone is **not** isolation; that was discovered
the hard way and is recorded as Law 11. Acceptance check 4 creates a
database — it must use all three.

## RETURN

Push the branch to `origin` and report:

- branch name and commit SHA
- diff summary — files, insertions, deletions
- both test commands and their full tails, pasted, not summarised
- anything you could not verify, stated plainly
- your working tree must be **clean**: `git status --porcelain` empty, no
  stashes, no untracked scratch files, no leftover worktrees. Report the
  output of `git status --porcelain` and `git worktree list`.

Do not merge. Do not push to `main`. Do not delete your branch — the
maintainer closes the order.

---

## RUBRIC — stated before the work, scored after

```text
TICKET: Restore the automated quality gate to green by repairing the one
        stale tier default left by rename QA-19.

RUBRIC (all binary, all observable):
  [ ] R1  `python -m unittest discover -s tests` reports zero errors
          attributable to tests/test_srs.py
  [ ] R2  `lyceum/srs.py` contains no tier string literal, proven by a
          test in the suite and not by inspection
  [ ] R3  A fresh temp database accepts a default-zone card, with all
          three isolation redirects in place
  [ ] R4  No file outside IN SCOPE is modified — diff reviewed line by line
  [ ] R5  Contributor's working tree clean and branch pushed; paperwork
          (CHANGELOG, punch list) filed by the maintainer on merge

SCORE: met / not met per line. Partial credit does not exist.
"Met" = demonstrated. Not asserted.
```
