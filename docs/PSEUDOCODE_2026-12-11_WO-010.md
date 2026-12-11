# WO-010 — Design specification, in pseudocode, before any code

**Shop:** Sentinel's Forge
**Author:** Claude (Opus 5) — sole implementer under the 2026-12-11 workflow
**Reviewer for this stage:** Grok (pseudocode review, BEFORE implementation)
**Reviewer after implementation:** ChatGPT / Codex (diff review)
**Baseline:** `729f70e`
**Source of findings:** Codex WO-009 independent audit, 2026-12-11

---

## 0. Status of these findings — I verified them myself first

Codex's report is a set of *claims*, exactly as my own register was, and
yesterday my register misquoted the source twice. So before designing
anything I read each finding against the code. **Seven of seven
confirmed.** The verification is recorded per item below, with the line
I read it from.

One of them is a defect **I introduced on 2026-12-10**, and one is the
**seventh** appearance of the same law I keep failing to apply.

---

## 1. The doctrine this specification follows

Each design below names the principle it rests on. These are standard,
long-established computing concepts, not house inventions:

| Principle | What it demands here |
|---|---|
| **Guard clause / structured early exit** | A branch that *declines* an operation must *terminate* that operation's path. Saying "no" and continuing is not a guard. |
| **Command–Query Separation** (Meyer) | A query (a declined delete) must not perform a destructive command (wiping a draft) as a side effect. |
| **Design by contract** — pre/postconditions | A routine that reports success must *verify* it, not assume it. Check the affected row count. |
| **ACID atomicity** | A logical save made of several writes either lands whole or not at all. A transaction boundary, not a bare loop. |
| **Declarative constraint over check-then-act** | An invariant enforced by application code between two connections is *not enforced*. Put it in the schema as a UNIQUE index. |
| **Single source of truth** | One resolver computes the planner day; every reader and every preview consults it. |
| **Event-driven invalidation** | Derived display state must be invalidated by *every* mutation path, not only the one the author happened to think of (keystrokes). |
| **Bounded viewport** | A container rendering an unbounded collection needs scrolling, or it silently truncates. |

**Filing order is A1 — consequence first.** Work the owner typed and
lost outranks a misleading sentence, however much easier the sentence is
to fix.

---

## W-01 · A1 · Delete destroys an unsaved worksheet

### The fault, verified

Read at `sentinel_personal_development.py:28585`. The no-selection exit
of the Goals delete handler is:

```
IF state.id IS NULL THEN
    LOG   "goal-delete: refused, nothing selected"
    CLEAR THE ENTIRE FORM                      ← destroys typed work
    SAY   "No saved goal was selected — cleared the form instead."
    RETURN
```

Type a new goal, press 🗑 by mistake, and **everything typed is gone**,
with no confirmation. The explanation appears *after* the destruction.

### Why this one stings

**This is the same defect family as D-01, which I closed yesterday.**
D-01 was "every return to the Goals page destroys the worksheet," and I
fixed it by removing `_clear_form()` from the room-entry path. The
*other* caller — a red destructive button — kept doing it.

**Law 11, seventh occurrence:** a guard that names one path must name
every path to the same data. I fixed one door and left its sibling.
A comment in that very handler notes GATE-32 P2 made this exit *speak* —
but **speaking is not a fix when the action itself is wrong.**

### Principle applied

**Command–Query Separation.** Declining to delete is a *query result*.
It must not clear the form. A clear is a destructive *command* and needs
its own deliberate control and its own confirmation.

### Design

```
PROCEDURE delete-goal-pressed
    IF state.id IS NULL THEN
        // Exit 1 of six. Declines, and destroys NOTHING.
        draft_present ← ANY of the worksheet fields hold non-blank text

        LOG "goal-delete: refused, nothing selected, draft_kept="
            + draft_present

        IF draft_present THEN
            SAY "Nothing to delete — this worksheet has not been saved
                 yet, so your typing is still here. Pick a saved goal
                 from the list to delete it, or press Save to keep this
                 one."
        ELSE
            SAY "Nothing to delete — pick a saved goal from the list."
        END IF

        RETURN          // the form is NOT touched on either branch
    END IF
    ... exits 2..6 unchanged (D-03) ...
```

**Deliberately NOT done:** no confirmation dialog offering to discard
the draft. The owner did not ask to clear anything; he pressed Delete
on a list selection that does not exist. Offering to destroy his work
in response to a mistake is the wrong affordance. A separate "Clear
form" control, if wanted, is a different ticket and the owner's call.

### Acceptance checks

1. New worksheet, title + plan typed, **no** goal selected → press 🗑 →
   **every field still holds its text**, status explains, log records
   `draft_kept=True`.
2. Empty worksheet, no selection → press 🗑 → status explains, nothing
   raised, log records `draft_kept=False`.
3. A **saved** goal selected → press 🗑 → D-03's confirm still appears
   and still names the goal, its check-in count and its planner count.
4. **Fault insertion:** restore `_clear_form()` into exit 1 → the new
   test must go RED.
5. **Real screen:** the owner performs check 1 himself. A headless probe
   has passed on this page while real clicks failed.

### Record to update

Register: file as **A1-01**, reopen nothing — this is NEW. Punch list:
this is the **seventh** Law 11 occurrence; the tally moves.

---

## W-02 · Urgent · Save reports failure after the goal is already written

### The fault, verified

Read at `:28505`–`:28535`. The unreadable-date branch I added
yesterday for D-02b is:

```
today, why, substituted ← resolve-planner-day()
IF today IS NULL THEN
    LOG "flow-carry: refused, unreadable date"
    SAY "Goal saved. The calendar date was not understood..."
    carry ← ""
END IF
TRY                                        ← NO GUARD. Falls straight in.
    planner-insert-task(today, title, goal_id)      ← today is NULL
```

**There is no `RETURN`, no `ELSE`, no `IF carry`.** So on a malformed
date the code announces a refusal and then **performs the thing it just
refused**, passing `NULL` as the day. The status is then overwritten
further down by a sentence reading **"the Planner for None."**

**This is mine, written 2026-12-10.** It is the mirror of a fault an
audit caught in my draft the same day — there, a refuse branch sat
*after* an unconditional return and could never run; here it runs and
stops nothing. **Both are the same error: treating a message as
control flow.**

### Related half, same region

Codex also reports the outer handler showing **"Could not save goal"**
after the goal row exists in SQLite, because the status composition
reads `today` and `substituted` on a path where the Matrix handoff
declined. The goal is saved; the message says it is not.

### Principle applied

**Guard clause.** A branch that declines must terminate the path.
And **separate outcomes must be reported separately**: "the goal saved"
and "the carry did not" are two facts, and collapsing them into one
sentence is how a true save gets reported as a failure.

### Design

```
PROCEDURE save-goal-carry
    // The goal row is ALREADY COMMITTED before this point. Nothing
    // below may report otherwise.
    ASSERT state.id IS NOT NULL

    today, why, substituted ← resolve-planner-day()

    IF today IS NULL THEN
        LOG "flow-carry: refused, unreadable date — " + why
        SAY "Goal saved" + saved-area-phrase + ". The calendar date was
             not understood, so nothing was added to the Planner — "
             + why
        RETURN                      // ← THE FIX. Nothing below runs.
    END IF

    planned   ← FALSE
    duplicate ← FALSE
    TRY
        rowid, outcome ← planner-insert-task(today, title, state.id)
        IF outcome = "duplicate" THEN duplicate ← TRUE
        ELSE IF outcome = "added"  THEN planned  ← TRUE
        END IF
    CATCH error
        LOG "flow-carry: FAILED insert — " + error
        planned ← FALSE
    END TRY

    // Two independent facts, reported as two facts.
    REPORT the goal as SAVED, always, naming its area
    REPORT the carry outcome separately: filed / already there / not landed
```

**Invariant to hold:** once the goal row is committed, **no path may
tell the owner it was not saved.** The carry is a second, reportable
operation.

### Acceptance checks

1. Type `13/40/2026` in the calendar box, press Save → goal **is**
   saved, status says so, says the date was not understood, and
   **zero** planner rows are written. Assert the row count.
2. Status must **never** contain the string `None`.
3. Force the Matrix handoff to decline → status reports the goal as
   saved and the carry as not landed; the edit id is retained.
4. Valid date → unchanged behaviour; the existing carry tests stay green.
5. **Fault insertion:** remove the `RETURN` → a test asserting zero
   planner rows on a malformed date must go RED.

### Record to update

Register: reopen **D-02b** as incomplete, with a dated correction noting
the refusal branch did not terminate. Punch list: add the class
*"a message treated as control flow"* — this is its second occurrence
in two days.

---

## W-03 · Urgent · The typed-date flag misses non-keyboard changes

### The fault, verified

`day_e._user_typed` is set on `<KeyRelease>` only (`:27997`). Codex
reports, and the binding confirms, that a change arriving by any other
route — paste via mouse or context menu, programmatic prefill, or the
`New` reset — leaves the flag stale. Consequences: Save schedules for
today while the box shows another date, and `New` resets the value while
the **previous preview stays on screen.**

### Principle applied

**Event-driven invalidation.** Derived state must be invalidated by
every mutation path. Binding to one input device is binding to one path.

The textbook mechanism for "notify me whenever this value changes,
however it changed" in this toolkit is a **variable trace** on the
widget's own value, not a keyboard event.

### Design

```
// Replace device-level binding with value-level observation.

BIND day_field TO an observable variable  day_var

PROCEDURE on-day-value-changed            // fires for ANY change
    IF the change came from our own programmatic sync THEN
        user_typed ← FALSE                // prefill is not a choice
    ELSE
        user_typed ← TRUE                 // the owner changed it
    END IF
    refresh-day-preview()                 // preview NEVER goes stale

PROCEDURE programmatic-sync-day(value)
    SET suppress_flag ← TRUE              // mark provenance
    day_var ← value
    SET suppress_flag ← FALSE
    user_typed ← FALSE
    refresh-day-preview()

PROCEDURE clear-form / new
    programmatic-sync-day(today)          // resets value AND preview
```

**Invariant:** `user_typed` answers exactly one question — *did the
owner choose the date currently in the box?* — and the preview on
screen always describes the value currently in the box.

### Acceptance checks

Exercise **every** path, not just the keyboard:

1. Keyboard entry → flag TRUE, preview matches.
2. Paste by context menu / middle-click equivalent → flag TRUE,
   preview matches.
3. Programmatic prefill from the goal's target date → flag FALSE.
4. **New** → value resets AND preview resets. (Currently the preview
   persists — assert it does not.)
5. **Load** a different goal → flag FALSE, preview shows the new goal's
   day.
6. Both write paths (➕ and Save) agree with the preview in all five.
7. **Fault insertion:** make the flag always TRUE, and separately always
   FALSE → tests must go RED in both directions. *Codex found my
   existing reset test passes when either reset assigns TRUE — that gap
   is closed here.*

### Record to update

Register: reopen **D-02a** and **D-08** as incomplete. Note that the
keyboard-only binding was the root, and the flag fix treated a symptom.

---

## W-04 · Urgent · Scoreboard save commits partially

### The fault, verified

Read at `:29505`. The save loop issues **one independent statement per
slot**, with a single `TRY` around the whole loop:

```
TRY
    FOR each slot
        issue UPDATE or INSERT          ← each commits on its own
    END FOR
CATCH error
    show "Could not save"               ← earlier writes ALREADY LANDED
```

Codex forced the second write of a two-edit save to fail: the error
appeared and **SQLite retained the first edit.** The owner is told the
save failed while half of it is on disk.

### Principle applied

**ACID atomicity.** One logical save is one transaction. All of it, or
none of it.

### Design

```
PROCEDURE scoreboard-save
    BEGIN TRANSACTION
    TRY
        FOR i, (measure_id, text) IN slots
            IF measure_id EXISTS THEN
                IF text IS NON-BLANK THEN  UPDATE that measure
                ELSE                       RETIRE that measure (active←0)
                END IF
            ELSE IF text IS NON-BLANK THEN INSERT a new measure
            END IF
        END FOR
        COMMIT
        LOG "scoreboard-save: committed n=" + count of writes
        SAY "Scoreboard updated."
        CLOSE
    CATCH error
        ROLLBACK                       // ← nothing is left half-applied
        LOG "scoreboard-save: ROLLED BACK — " + error
        SAY "Could not save — nothing was changed. " + error
        KEEP THE DIALOG OPEN           // his typing survives the failure
    END TRY
```

Note the message now states a **true postcondition**: *nothing was
changed.* Today's message implies that and is false.

### Open question for Grok

The existing `_db_exec` helper commits per call. Does this project
already have a transaction-scoped helper, or does W-04 need one? **If a
new helper is required, that is a shared-infrastructure change and I
want it reviewed before I write it**, because every other multi-write
path in the application is a candidate for the same treatment and I do
not want to invent a second convention.

### Acceptance checks

1. Inject a failure on the **second** write of a two-edit save → read
   back the rows → **neither** edit is present.
2. Successful save of 2, 3 and 5 edits → all land.
3. Dialog stays open on failure with the typed text intact.
4. **Fault insertion:** remove the ROLLBACK → the read-back test goes RED.

---

## W-05 · Urgent · Same-goal, same-day planner duplicate races

### The fault, verified

Read at `:26577`. The dedup is **check-then-act**:

```
IF goal_id IS NOT NULL THEN
    row ← SELECT 1 FROM planner_tasks WHERE goal_id=? AND day=? LIMIT 1
    IF row EXISTS THEN RETURN "duplicate"
END IF
... compute sort_order ...
INSERT the row
```

Between the `SELECT` and the `INSERT` there is no lock and no
constraint. Codex ran two connections: **both passed the check, both
inserted.**

### Principle applied

**Declarative constraint over check-then-act.** This is the classic
time-of-check-to-time-of-use race. An invariant that must hold across
connections belongs in the **schema**, where the database enforces it —
not in application code that cannot see the other connection.

### Design

```
// 1. SCHEMA — the invariant, enforced where it cannot be raced.
CREATE UNIQUE INDEX IF NOT EXISTS ux_planner_goal_day
    ON planner_tasks (goal_id, day)
    WHERE goal_id IS NOT NULL;

    // The partial predicate is REQUIRED. Manual tasks carry
    // goal_id = NULL, and many may legitimately share one day. A
    // plain UNIQUE index would forbid that and break hand-entered
    // planning. (SQLite treats NULLs as distinct in a UNIQUE index,
    // so this is belt-and-braces — but the predicate states the
    // intent to the next reader, which is the point.)

// 2. APPLICATION — keep the fast path, and HANDLE the loser.
PROCEDURE planner-insert-task(day, title, goal_id)
    IF goal_id IS NOT NULL THEN
        IF a row already exists for (goal_id, day) THEN
            RETURN 0, "duplicate"          // cheap, common case
        END IF
    ELSE IF title duplicates an existing title for that day THEN
        RETURN 0, "duplicate"
    END IF

    TRY
        INSERT the row
    CATCH unique-constraint-violation
        // We lost the race. This is the CORRECT outcome, not an error:
        // the invariant held. Report it exactly as the check would.
        LOG "planner-insert: lost the (goal_id, day) race — deduped"
        RETURN 0, "duplicate"
    END TRY

    RETURN rowid, "added"
```

### Migration note — needs care

An existing database **may already contain duplicate `(goal_id, day)`
rows**, created before the index. Creating a unique index over
offending data **fails**. So:

```
PROCEDURE migrate-planner-uniqueness
    duplicates ← SELECT goal_id, day, COUNT(*) FROM planner_tasks
                 WHERE goal_id IS NOT NULL
                 GROUP BY goal_id, day HAVING COUNT(*) > 1

    IF duplicates IS NOT EMPTY THEN
        LOG the exact count and the affected ids BEFORE touching anything
        // DO NOT silently delete the owner's planner rows.
        // Keep the LOWEST rowid per group (the first one filed) and
        // DETACH the rest by setting goal_id ← NULL, so the task
        // SURVIVES as a manual task and nothing he meant to do
        // disappears.
        FOR each duplicate group
            keep MIN(rowid); SET goal_id ← NULL on the others
        END FOR
        LOG "planner-migrate: detached n rows, deleted 0"
    END IF

    CREATE the unique index
```

**I will not write a migration that deletes his planner rows.**
Detaching preserves the task and loses only the goal link.

### Acceptance checks

1. Two connections, concurrent insert of the same `(goal_id, day)` →
   exactly **one** row; the loser returns `"duplicate"`.
2. Sequential same-day same-goal → `"duplicate"`, as today.
3. Distinct days → both accepted.
4. **Manual tasks with `goal_id = NULL` sharing one day → all accepted.**
   This is the regression the index could cause and must not.
5. Migration over a database seeded with pre-existing duplicates →
   row count **unchanged**, extras detached not deleted, index created.
6. **Fault insertion:** drop the index → test 1 goes RED.

---

## W-06 · Schedule · D-07's area message is overwritten

### The fault, verified

The create confirmation at `:28439` names the area correctly — then on a
successful carry, the status composition near `:28554` **replaces the
whole sentence**, and the replacement names neither the area nor the
missing-target-date warning. So D-07 is correct for about one instant.

My gate asserted the string was *built*. It never asserted what remained
**visible after the full callback**. That is a gate testing the author's
intention rather than the owner's experience.

### Principle applied

**Test the observable postcondition**, not an intermediate value.

### Design

```
// Compose ONE final sentence from the facts, rather than writing the
// status twice and letting the second overwrite the first.

PROCEDURE report-save-outcome
    parts ← [ verb + " goal #" + id + " in " + area + ": " + title ]

    IF the goal has no readable target date THEN
        APPEND " — but it has NO TARGET DATE, so it cannot be tracked
                as on-track or overdue."
    END IF

    IF a carry was attempted THEN
        APPEND the carry outcome: filed into <box> + <day>
                                / already there
                                / did not land
    END IF

    SAY  join(parts)        // ONE write. Nothing overwrites anything.
```

### Acceptance checks

1. New goal, valid date, successful carry → the **final** status contains
   the area.
2. New goal, **no** target date, successful carry → final status contains
   the area **and** the warning.
3. Assert on the final value after the whole callback, never on an
   intermediate write.
4. **Fault insertion:** substitute a fixed wrong area → RED. *Codex
   found my current gate passes under exactly that substitution.*

---

## W-07 · Schedule · D-09 truncates above the window height

### The fault, verified

Codex: with **30** synthetic measures on a 617 px display, Tk created 30
entries, **mapped 12**, and left the final entry **1 px** tall. Save
stayed reachable; there is no scrollbar. My fix grows the window by one
row per measure (`:29434`), which is unbounded and eventually exceeds
the screen.

My real-render test used five measures and therefore proved the easy
case. **The five-row case working is not the claim I should have made.**

### Principle applied

**Bounded viewport.** A container rendering an unbounded collection must
scroll. Growing without limit transfers the problem to the display.

### Design

```
PROCEDURE size-the-editor
    needed    ← header + (row_height × row_count) + button_row
    available ← screen_height − margin
    height    ← MIN(needed, available)      // never exceed the screen

    IF needed > available THEN
        PUT the rows inside a SCROLLABLE viewport
        // The pattern already exists in this codebase: the Goals
        // worksheet uses a Canvas + Scrollbar + inner Frame with a
        // mouse-wheel binding. REUSE it rather than inventing a second.
    END IF

    // Independent of scrolling: the button row keeps side=BOTTOM and is
    // packed BEFORE the body, so it can never be starved. (This is the
    // 7-pixel-Save fix from 2026-12-10 and it stays.)
```

### Acceptance checks

1. 30 measures on a short display → **every** entry reachable by scroll
   and by keyboard Tab; none under 20 px once scrolled to.
2. Save button ≥ 20 px tall and within the window in all cases.
3. 3 and 5 measures → **no** scrollbar appears; unchanged appearance.
4. Window height never exceeds the screen height.
5. **Fault insertion:** remove the MIN clamp → test 4 goes RED.

---

## W-08 · Source finding · V2MOM delete reports success for zero rows

### The fault, verified

Read at `:10298`:

```
TRY
    DELETE FROM v2mom_goals WHERE id = ?
CATCH error
    LOG failure ; RETURN FALSE
END TRY
LOG "committed" ; RETURN TRUE        ← even when zero rows matched
```

A stale selection — the row already gone — deletes nothing and is
reported as a committed delete. Codex also notes the confirmation can
name the **edited** vision text rather than the **stored** row, so the
owner can be asked to confirm deleting something by a name that is not
what is in the database.

### Principle applied

**Design by contract — verify the postcondition.** "I asked" is not
"it happened." And **confirm against stored state**, not against
unsaved edits in a widget.

### Design

```
PROCEDURE v2mom-delete(id)
    TRY
        affected ← DELETE FROM v2mom_goals WHERE id = ?
    CATCH error
        LOG "v2mom-delete: FAILED id=" + id + " — " + error
        RETURN "failed"
    END TRY

    IF affected = 0 THEN
        LOG "v2mom-delete: no such row id=" + id + " (stale selection)"
        RETURN "missing"            // three outcomes, not two
    END IF

    LOG "v2mom-delete: committed id=" + id + " rows=" + affected
    RETURN "deleted"

PROCEDURE v2mom-delete-pressed
    // Confirm against what is STORED, never the edited widget text.
    stored ← SELECT vision FROM v2mom_goals WHERE id = ?
    IF stored IS EMPTY THEN
        LOG "v2mom-delete: refused, id not in the table"
        SAY "That entry is no longer there — the list has been refreshed."
        REFRESH ; RETURN
    END IF

    ASK "Delete “" + stored.vision + "”?"      // the stored words
    ...
    SWITCH v2mom-delete(id)
        CASE "deleted" → SAY it is gone ; REFRESH
        CASE "missing" → SAY it was already gone ; REFRESH
        CASE "failed"  → SAY it could NOT be deleted ; DO NOT refresh
    END SWITCH
```

### Acceptance checks

1. Normal delete → `"deleted"`, row gone, list refreshed.
2. Stale id (row removed behind the dialog) → `"missing"`, the owner is
   told it was already gone, **no false success**.
3. Forced DB error → `"failed"`, the list is **not** refreshed.
4. Rename the vision without saving, then delete → the confirm shows the
   **stored** text.
5. **Fault insertion:** invert the result handling → RED. *Codex found
   my current gate passes under that inversion.*

---

## W-09 · Test integrity · Nine of my gates cannot fail

Codex inserted one representative fault per new test. **19 of 28
rejected it. 9 stayed green**, specifically when:

| # | The fault that slipped through | Belongs to |
|---|---|---|
| 1 | removed the goal/day predicate | W-05 |
| 2 | replaced a named delete prompt with generic wording | D-03 |
| 3 | made either `_user_typed` reset assign TRUE | W-03 |
| 4 | made the invalid-date return unreachable | W-02 |
| 5 | disabled the unsaved-calendar guard | D-13b |
| 6 | inverted V2MOM's delete-result handling | W-08 |
| 7 | restored the obsolete raw DDL | D-06 |
| 8 | substituted a fixed wrong area | W-06 |
| 9 | bad-date gate passes with any nonliteral expression | D-08 |

**Every one of these is a gate asserting that code *exists* rather than
that behaviour *is correct*.** That is the same mistake in nine places:
I tested the shape of my fix instead of the outcome the owner gets.

### Principle applied

**Test the result, not the implementation.** Where the result is
observable, assert the observable: the database row, the visible status
string, the surviving draft — not the presence of an identifier.

### Design

```
FOR each of the nine
    REPLACE the structural assertion with a RESULT assertion:
        - W-05: insert twice, COUNT the rows
        - D-03: read the confirm's actual message text
        - W-03: drive each input path, read the resolved day
        - W-02: COUNT planner rows after a malformed date
        - D-13b: press the button unsaved, COUNT the rows
        - W-08: call the routine, assert the returned outcome
        - D-06: query sqlite_master on a real file
        - W-06: read the FINAL visible status after the callback
        - D-08: assert the message equals the resolver's reason
    THEN re-run Codex's own inserted fault and require RED
END FOR
```

**No ticket in this work order is closed while its gate cannot fail.**

---

## W-10 · Paperwork corrections

Codex found my records overstating in four places. Each is corrected
with a dated note; **no history is rewritten.**

| Claim I made | The truth | Where |
|---|---|---|
| **29 commits** in the range | **22 reachable, 19 first-parent.** I used `git log --since`, which swept in commits from before the range. **Verified myself.** | WO-009 memo, register |
| An empty editor **would have retired every measure** | **It could not.** With no loaded ids every slot has `measure_id = NULL`, and the retire branch requires one. **Verified at `:29505`.** The read-failure refusal is still right; my justification was inflated. | D-09 commit, register |
| **67 cleared worksheets** | 67 `form=cleared` events. **Nobody counted how many held typed text.** The defect is real; the number proves clears, not losses. | register, journal |
| README/wiki test count | README says **1,224**; the wiki attaches that figure to `7f18de0`, which predates WO-001. Record **1,252 at `729f70e`**. | README, Testing-and-QA, Engineering-Index |

Also: **WO-002 exposes a local absolute user-profile path in a PUBLIC
repo.** Replace with a user-relative example. The repo is public and the
owner's folder names are not public information.

And the AGENTS.md pytest-skip note is **environment-specific** — Codex
saw all 22 room tests run under both runners. Reword from a fact about
the suite to an observation about one machine.

---

## Explicitly OUT of scope for WO-010

- **D-04's historical orphan provenance.** Codex reproduced a *new*
  overwrite path (malformed target text erasing a stored date) — that is
  real and is filed, but the original 48-orphan provenance is still
  unknown and I will not guess at it.
- **The `study_db` early return** that lets an already-migrated schema
  skip repair. Noted, not designed here; it needs its own ticket.
- **PR #54** (Grok's Matrix-decline patch). It overlaps **W-02**. I am
  not adopting or rejecting it in this document — see the question below.
- **The Antigravity reader sash branch.** Untouched. Unmerged work.
- **Any layout change to the Goals worksheet's vertical order.** Still
  the owner's real-screen judgement.

---

## Questions I need answered before I write code

1. **W-04:** does a transaction-scoped DB helper already exist, or do I
   add one? If I add one it becomes shared infrastructure and sets a
   convention — I want that reviewed, not assumed.
2. **W-02 vs PR #54:** Grok's draft addresses the Matrix-decline half.
   Should I design W-02 whole and supersede it, or design only the
   missing `RETURN` and let #54 cover the rest? **Two patches to one
   code region is how a merge conflict becomes a defect.**
3. **W-05 migration:** I propose **detaching** duplicate planner rows
   (`goal_id ← NULL`) rather than deleting them. Confirm that is the
   right call — it is the owner's data and deletion is irreversible.
4. **W-01:** is "no confirmation dialog, just refuse and keep the draft"
   the right affordance, or does the owner want an explicit *"Discard
   this draft?"* option?

---

*Order of implementation, pending review:*
**W-01** (work loss, live today) → **W-02** → **W-03** → **W-04** →
**W-05** → **W-09** alongside each → **W-06** → **W-07** → **W-08** →
**W-10** with each commit.

---

# APPENDIX A — Grok pseudocode review, resolved

**Reviewed:** `0a00154` (design) against `729f70e` (source)
**Date:** 2026-12-11
**Outcome:** W-01 approved to ship first, with two corrections. **Six
design errors found. One claim of mine was a blind acceptance check —
inside the document written to eliminate blind gates.**

Every claim below was re-verified against the source before acceptance.
The line I read it from is cited. **Grok was right on twelve of
thirteen points; the thirteenth is imprecise but its advice stands.**

## A.1 — ACCEPTED: my `draft_present` test could not fail

`day_e` is prefilled with today at construction (`:27975`) and the area
badge always carries a label. So "any field holds text" is **always
true**, and acceptance check 2 ("empty worksheet → `draft_kept=False`")
**could never fail.**

**Corrected definition.** `draft_present` counts ONLY fields the owner
must fill himself:

```
draft_present ← ANY non-blank among
                  title, why, obstacles, skills, people, plan-of-action,
                  target-date
                // NOT the calendar box  — prefilled with today (:27975)
                // NOT the area badge    — always carries a label
```

Verified: `target_e` is **not** prefilled at construction — it is only
written by `_load` (`:28271`) — so text there is a genuine signal.

## A.2 — ACCEPTED: the eighth path is the goal list, not another clear

**This is the finding of the review.** Verified at `:28303`:

```
PROCEDURE goals-on-select            // the GOALS list
    sel ← listbox.curselection()
    IF sel is valid THEN  _load(records[sel])      // ← NO DIRTY CHECK
```

Click a saved goal while a half-typed new worksheet is on screen and
`_load` overwrites every field. **The work is gone, silently.**

And the contrast proves it is an oversight rather than a decision — the
**Review** room's `_on_select` does:

```
    _save(silent=True)      // ← the guard this one lacks
    _load(day)
```

**Same shape, two rooms, one guard. Law 11, eighth occurrence.**

`_clear_form` has four live call sites, verified: delete-with-no-id
(`:28593`), delete-with-stale-id (`:28635`), committed delete (`:28679`),
and New/panel-build (`:28698`). **The stale-id exit also wipes**, and if
the owner had edited the loaded goal those edits are lost — same family,
lower severity, because a goal *was* selected.

**Filed as W-11 (list click) and W-12 (stale-id exit). NOT folded into
W-01.** Grok's reasoning accepted: tonight's fix stays one scoped
change. **Law 11 is NOT closed; it is now at eight.**

## A.3 — ACCEPTED, AND IT KILLS MY OPEN QUESTION: the helper exists

I asked whether to invent a transaction helper. **I should have
searched first.** Verified: `study_db.transaction` exists
(`study_db.py:1400`), is imported in this very file as
`_db_transaction` (`:33`), and is already used for four paired writes
(`:7069`, `:11002`, `:11696`, `:12501`) each commented *"atomic: both or
neither."*

**I was one grep away from inventing a second convention for something
the file already does four times.**

Two corrections to the W-04 design, both accepted:

```
PROCEDURE scoreboard-save
    TRY
        WITH _db_transaction() AS con        // the EXISTING helper
            FOR each slot
                con.execute(...)             // on the YIELDED connection
            END FOR
        END WITH
    CATCH error                              // ← OUTSIDE the WITH block
        LOG rollback ; SAY "nothing was changed" ; KEEP DIALOG OPEN
    END TRY
```

- **The statements must run on the yielded connection.** `_db_exec`
  opens its *own* connection and commits before returning, so a `BEGIN`
  wrapped around `_db_exec` calls covers nothing.
- **The `except` must sit OUTSIDE the `with`.** An exception caught
  *inside* sqlite3's connection context is a clean exit — **and a clean
  exit commits.** Catching it inside would commit the partial write the
  design exists to prevent.

## A.4 — ACCEPTED: `MIN(rowid)` keeps the wrong row

My migration kept the lowest rowid. Grok's argument, accepted: these
duplicates were filed **later**, usually because the plan text changed,
so **the older row is the stale one.**

```
    keep     ← the row with the greatest updated_at
               (ties broken by the greatest id)
    detach   ← all others: goal_id ← NULL

    BEFORE the write, LOG each detached row's id, old goal_id, day and
    title, so the unlink is reversible FROM THE LOG, and state in the
    log that the line REMAINS on that day as an unlinked task.
```

Also accepted: the index must go in the **post-`ALTER` block**, inside
`transaction()`, **after** the detach — beside the existing non-unique
`idx_planner_goal_day`. **A unique index placed in the main `CREATE`
script runs before the `ALTER` on an old database and aborts the
migration.** That warning is already written in `study_db.py`.

And the partial `WHERE goal_id IS NOT NULL` is kept as a **statement of
intent**, not as the protection — SQLite already treats NULLs as
distinct in a unique index, so many manual tasks may share a day
regardless.

## A.5 — ACCEPTED, AND THIS IS THE SHARPEST FINDING: my W-02 acceptance check was blind

I specified: *"a malformed date → assert **zero** planner rows."*

**That test passes with or without the fix.** Verified at
`study_db.py:242` — `planner_tasks.day` is `TEXT NOT NULL`. So passing
`None` **raises**, the bare `except` swallows it, and no row is stored
**either way.** Removing the `RETURN` does not change the count.

**What changes is the visible status**, which becomes *"the Planner for
None."* **So the assertion must be on the final status string.**

I wrote a blind acceptance check in the document whose own W-09 exists
to eliminate blind gates. That is the habit, not an accident, and it is
now on the record twice.

## A.6 — ACCEPTED: W-02 as written would undo PR #54

My procedure resolves the planner day **before** knowing whether the
Matrix accepted the carry. Used as the whole carry, **it would file a
planner row on a declined handoff** — exactly what #54 fixed.

**Resolution:** keep PR #54. Add **only** the missing `RETURN`, placed
**inside #54's `landed` branch**. Do not reimplement the carry.

And the refusal branch must call **the same single final sentence W-06
composes**, including the area — not a second hand-written sentence,
which would drift.

One more accepted correction: my acceptance case *"type `13/40/2026`"*
only refuses when `_user_typed` is set, and a **paste** leaves it false
— which is the W-03 hole. **Until W-03 lands, the W-02 test must enter
the date by keystroke.**

## A.7 — ACCEPTED: three W-09 replacements are still structural

| Item | My replacement | Why it is still the old habit |
|---|---|---|
| **D-03** | read the confirm's message text | Must be the string `askyesno` **receives when the handler runs** — reading it from the source is the gate that stayed green |
| **D-08** | assert the message equals the resolver's reason | Must **open the dialog from the button** and compare — a source search is what passed "any nonliteral expression" |
| **W-03** | assert the reset assigns False | **Still an assertion about a variable.** Must read the day that would be **inserted** |

And **D-06 corrected**: the fresh-file test
(`test_a_fresh_memory_cards_table_uses_the_current_tiers`) **already
exists and already queries `sqlite_master` on a new file** — yet a fault
still got through. **The gap is the OLD-file migration**: build a
database with the obsolete DDL, run `init_study_db()` on it, read the
repaired definition. I verified that path by hand on 2026-12-10 and
**never turned it into a test.**

## A.8 — PARTLY ACCEPTED: W-07's pattern, with one correction to the review

Grok states *"The Goals worksheet is packed. It is not a canvas."*
**That is imprecise** — verified: `_build_goals_panel` contains **two
`tk.Canvas` calls** (`:27559`, `:27784`). A canvas scroll pattern does
exist in that panel.

**But the substantive advice is right and is adopted**, because it does
not depend on which file to copy from:

- The editor is **its own Toplevel**, so no dashboard scroll helps it.
- **Scroll only the slot list.** The button row stays **outside** the
  canvas, packed `side=BOTTOM` first — the 7-pixel-Save fix stands.
- **`Tab` does not scroll a canvas.** Without a focus handler that moves
  the view, acceptance check 1 can pass on a scrolled coordinate while
  the focused row is hidden.
- **Measure in root coordinates after the view moves.** `winfo_y()` is
  relative to the parent — **and this shop has already shipped a passing
  test built on that misreading.** Mine, yesterday.

## A.9 — ACCEPTED: W-08 would have reported every delete as missing

My design read "affected rows" from `_db_exec`. Verified: `_db_exec`
returns `_db_exec_fn(...)` typed `-> int`, which is **`lastrowid`**, and
each call opens a fresh connection. **A successful `DELETE` returns 0
there** — so "0 means missing" would report **every** delete, including
a real one, as a stale selection.

**Use `cursor.rowcount` on the connection that ran the statement.**
Confirm wording unchanged: the **stored** vision, not the widget's
`_get("vision")`.

## A.10 — Accepted as-is

**W-01's affordance** (refuse, keep every field, **no** discard dialog —
`＋ New` is already the blank-form control; a dirty check belongs on
**New** later if the owner asks). **W-06** (one status write after the
whole callback). **W-10** (correct in place, leave history; Grok did not
re-verify the 22 — **I did**).

## A.11 — Revised implementation order

**W-01** (field list narrowed) → **the `RETURN` inside #54's `landed`
branch** → **W-03's trace on every writer** → **W-04 on the existing
transaction** → **W-05's index after the detach** → then W-06, W-07,
W-08, and W-11/W-12, with W-09's gates alongside each.

## A.12 — The honest tally

Grok found **six design errors** before any of them became code:

1. An acceptance check that could not fail (`draft_present`).
2. **An acceptance check that was a blind gate** (the planner row count).
3. A carry design that would have **undone a working patch**.
4. A **helper invented** that already existed, four uses away.
5. A migration keeping the **wrong row**.
6. A rowcount read that would have reported **every delete as missing**.

Plus the **eighth Law 11 path**, which neither Codex nor I found.

**Every one of these would have been code by now without this stage.**
