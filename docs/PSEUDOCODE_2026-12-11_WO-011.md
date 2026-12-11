# WO-011 — corrective design, in pseudocode

**Author** Claude (implementing maintainer)
**Date** 2026-12-11
**Trigger** Codex Stage-4 audit of `67c0e00..925d365`
**Status** DESIGN ONLY. No source or test file is edited by this document.
**Next** Grok reviews this pseudocode. Implementation waits for the
proprietor's authorization.

---

## 0. Disposition of every Stage-4 finding

I verified each finding against the source myself before accepting it.
**All six are confirmed.** Two of them are mine twice over — the same
mistake class I had just fixed elsewhere in the same sprint.

| Item | Codex says | My finding | Evidence I ran |
| --- | --- | --- | --- |
| W-05 migration atomicity | Detach commits without the index | **CONFIRMED** | My planner `except` is at `study_db.py:1073`; the durable `con.commit()` is at `:1159`. **Corrected: I first cited `:1157` as my swallow — that line is the Eisenhower rename's `except`. Grok caught it. The defect stands; my line number did not.** |
| W-05 duplicate outcome | Losing caller raises instead of returning `duplicate` | **CONFIRMED** | SQLite says `UNIQUE constraint failed: t.goal_id, t.day` — **the index name is not in it**, so my `if "ux_planner_goal_day" in str(e)` can never match |
| W-11 Goals selection | Guard misses loaded-goal edits and date-only drafts | **CONFIRMED** | `_draft_in_progress` returns `False` whenever `state["id"] is not None`, and never inspects the calendar box |
| W-07 Scoreboard focus | Handler defined, never attached | **CONFIRMED** | `_show_focused` occurs exactly twice in the file: the `def`, and `= None`. It is dead code |
| W-09 verification | 9 of 15 planted faults survived | **CONFIRMED in part** (see §5) | My D-06 gate reads the **DDL text** only; it never seeds a GREEN/YELLOW/RED row nor asserts the value mapping |
| W-10 records | 37 across 13, not 49 across 15 | **CONFIRMED** | Counted the committed `.md` files in the range: **37 across 13**. My 49/15 included a **gitignored** `.txt` (9) and the 3 functional defaults |

### Two admissions worth naming

**The migration repeats the W-04 lesson in reverse.** W-04 exists
because an `except` *inside* a transaction block is a clean exit and a
clean exit commits. I fixed that for the scoreboard, then shipped the
same shape in the migration: catch, log, fall through, and let the outer
`con.commit()` persist a half-finished invariant. **Law 11 — a guard
that names one path must name every path to the same data — now stands
at NINE.**

**W-10's own close-out overstated a claim.** The item whose subject is
*my overstated claims* carried an overstated claim. 49/15 counted a file
git never publishes and three defaults I deliberately kept. The correct
figure is **37 occurrences across 13 committed files in the audited
range**, with 3 functional occurrences retained.

### Where I do not fully agree

Codex groups the surviving W-03, W-06, W-09 and W-12 mutations with the
behavioural defects. Its own text then says the audit "did not reproduce
those planted failures in the corresponding shipped behavior." I read
those four as **test-strength defects, not behaviour defects** — the
shipped behaviour is correct and the gate is too weak to prove it. They
are still defects and still fixed in §5; the distinction matters only so
the register does not record four behaviour regressions that do not
exist. If Codex has a behavioural reproduction for any of the four, that
changes my conclusion and I want it.

---

## 1. W-05a — the Planner upgrade becomes one unit

**Textbook.** Silberschatz, Korth & Sudarshan, *Database System
Concepts* 7e §17.4, transaction atomicity: every write needed to
establish one invariant is one unit. Detaching duplicate links and
installing the uniqueness index are halves of a single invariant — "at
most one linked task per goal per day." Committing the first without the
second leaves the database in a state **neither** version intended:
links already removed, nothing stopping the next duplicate.

**Why a savepoint and not a transaction.** `init_study_db` owns the
connection and commits later at `:1159`. A nested `BEGIN` would fail;
`SAVEPOINT` nests legally and rolls back to its own boundary.

~~~text
AFTER the base schema script has run, on the SAME connection:

    OPEN savepoint PLANNER_UPGRADE

    ensure the goal-link column exists        # ALTER on a legacy table
    ensure the non-unique lookup index exists

    FOR each (goal, day) group holding more than one linked row
        order that group by last-updated DESC, then id DESC
        keep the goal link on the FIRST row of that order
        FOR every other row in the group
            log id, day, goal, title            # enough to reverse by hand
            clear ONLY its goal link            # the task itself survives
    install the partial unique rule on (goal, day) WHERE goal link IS NOT NULL

    VERIFY by reading the installed rule back:
        it is unique
        its columns are exactly (goal, day)
        its predicate restricts to linked rows
    IF the read-back does not match
        treat as failure

    IF anything above failed
        ROLL BACK TO savepoint PLANNER_UPGRADE      # the detach is undone
        RELEASE the savepoint
        report the failure through the initialization error path
        mark goal-linked Planner writes UNAVAILABLE for this run
    ELSE
        RELEASE savepoint PLANNER_UPGRADE
        record the committed result ONLY after the owning commit succeeds
~~~

**The unavailable state, and why I am choosing it.** Codex offered
either surfacing through the init error path or a reported unavailable
state. I propose **both, in that order**: report the failure loudly, and
refuse goal-linked Planner writes for the remainder of the run. The
reasoning is that without the index the duplicate guard is gone, and the
old check-then-act guard is the very thing W-05 removed — so continuing
would silently reintroduce the defect this item exists to fix. Manual
Planner tasks are unaffected and must keep working; the owner loses the
goal-carry, not his planner.

**Acceptance.**

| Case | Expected |
| --- | --- |
| Legacy table with no link column, upgrade run twice | 120 synthetic manual rows identical both times; second run a no-op |
| Linked duplicates differing by last-updated | newest keeps the link; others detached, still present on their day |
| Duplicates with equal last-updated | highest id keeps the link |
| Many manual rows sharing one day | all survive; none detached |
| Failure injected **after the first detach** | reopen the file: every goal link byte-identical to the fixture's start |
| Failure injected **during index creation** | same — detach undone, and the failure is visible |
| An index of the same name with an incompatible definition | diagnosable failure, not a silent pass |
| His real profile: 120 rows, 0 linked, 0 duplicates | strict no-op; index created; **zero** rows written |

Every case runs against a disposable database guarded by
`assert_not_live_db`.

---

## 2. W-05b — report the outcome the write actually produced

**Textbook.** *Database System Concepts* 7e §§17.5, 18.4. A read
followed by a write is a race between callers. Keep the invariant in the
database and **derive the application's answer from the statement that
ran**, not from a parsed error message.

**Why the shipped version cannot work.** It inspects
`str(IntegrityError)` for the index name. Measured on SQLite 3.49.1, the
message is `UNIQUE constraint failed: t.goal_id, t.day` — **no index
name**. So the branch never matches and the exception propagates, which
is the opposite of the documented `duplicate` contract.

**Measured trap that shapes this design.** With
`ON CONFLICT (...) DO NOTHING`, a conflicting insert returns
**`rowcount = 0` but `lastrowid = 1`** — the id of the row that was
already there. Reading `lastrowid` would report a duplicate as a fresh
insert. That is precisely the W-08 mistake (`_db_exec` returns
`lastrowid`), so this design reads **`rowcount`, on the cursor that ran
the statement.**

~~~text
WHEN filing a task that carries a goal link:

    run ONE insert, with a do-nothing action scoped to the exact
    (goal, day) uniqueness rule for linked rows

    read the affected-row count FROM THAT STATEMENT'S CURSOR
    # not lastrowid: on a conflict lastrowid names the EXISTING row

    IF count is 1
        return (new row id, ADDED)
    IF count is 0
        log that the race was lost and deduped by the rule
        return (0, DUPLICATE)

    # any other integrity failure is NOT this rule's business
    IF the database refused for another reason, or failed
        surface it to the caller unchanged

WHEN filing a task with NO goal link
    keep the existing title-similarity rule unchanged
    many manual tasks may legitimately share one day
~~~

**Acceptance.**

- Two connections file the same (goal, day): exactly one `added`, one
  `duplicate`, **one** persisted row.
- Same goal, different days → both `added`. Different goals, same day →
  both `added`.
- Manual tasks: three on one day all persist (**measured: 3/3**).
- An unrelated constraint violation still reaches the caller as a
  failure, not as `duplicate`.
- Every goal-carry **caller** shows the duplicate wording — the helper
  passing is not sufficient, because W-08 proved a caller can silently
  stop honouring a changed return.
- The conflict-target syntax is confirmed on the project's interpreter
  before use (**measured: parses on 3.49.1**).

---

## 3. W-11 — protect any unsaved work, not just a titled new draft

**Textbook.** Dix, Finlay, Abowd & Beale, *Human–Computer Interaction*
3e ch. 7: **predictability** (the owner can anticipate what a click
does), **observability** (he can see what state he is in), and
**recoverability** (he can get back). The shipped guard delivers all
three for one case and none for the others.

**What is actually unprotected.** `_draft_in_progress` returns `False`
the moment a goal is loaded, so **edits to a saved goal are discarded
without a word**. It also never reads the calendar box, so a worksheet
whose only deliberate content is a chosen Planner date counts as empty.

**Design: a reference state, not a field checklist.** A checklist is how
the first version became unfalsifiable — "any field" was always true
because the date is prefilled and the area badge always carries a label.
Instead, capture a normalized snapshot after every event that makes the
form authoritative, and compare against it.

~~~text
REFERENCE STATE
    captured after: a successful load, a successful save, a form reset
    contains: every editable value the row switch would replace --
        title, why, obstacles, skills, people, plan, target date,
        life area, status, progress, baseline,
        and the calendar date TOGETHER WITH its provenance flag
    a machine write enters the reference state and is NOT an edit
    # this is why W-03's provenance flag exists; it is load-bearing here

DIRTY  =  current editable values differ from the reference state
       OR the calendar date was changed BY THE OWNER since capture

WHEN a different goal is selected:
    remember the current goal id and the visible selection index
    IF DIRTY
        ask the owner whether to discard
        IF he declines
            restore the previous selection WITHOUT re-entering this handler
            leave the form and its reference state untouched
            say that his work was kept
            STOP
    read the requested goal
    IF it cannot be read
        leave the form untouched
        restore the previous selection
        say what failed
        STOP
    populate the worksheet
    CAPTURE a fresh reference state
~~~

**The recursion hazard, named.** Restoring the selection programmatically
can re-fire the selection handler, which would ask again, restore again,
and loop. The restore must suppress the handler for its own write — the
same provenance problem as W-03, and it gets the same shape of answer: a
flag that says "this write is mine, not his."

**Unchanged on purpose.** The Delete button's refusal keeps its current
behaviour; W-01 is passing and is not reopened.

**Acceptance.**

| Case | Expected |
| --- | --- |
| Loaded goal, nothing touched, switch rows | no prompt; the new goal loads |
| New draft with a title, switch rows | prompt; on decline the title is still there |
| **Saved goal with an edited field**, switch rows | prompt; on decline the edit survives |
| **New draft whose only content is a typed date**, switch rows | prompt |
| Date filled by the machine (prefill, sync, New) | **no** prompt |
| Decline | previous selection highlighted, form intact, no second prompt |
| Accept | requested goal loaded, fresh reference state |
| Load fails | active form preserved, selection restored, failure visible |

**The gate is now a REAL result gate.** My earlier claim — that Tk will
not dispatch to an unmapped widget — was the wrong diagnosis, and Grok
was right that the handler can be driven. The actual blocker is measured
below (§10): the Goals listbox ships `exportselection=False`, and
`event_generate("<<ListboxSelect>>")` does not fire on such a listbox.

The gate therefore sets `exportselection=True` **on the widget, for the
duration of the test only**, drives the real selection, and restores the
shipped value in a `finally`. Verified end to end: the confirmation
fired with its real text, the draft survived a decline, and the widget
came back to `exportselection=0`.

`exportselection=False` is not a bug to be removed — Law 6 and the
owner's QA of 2026-07-25 require it, because Tk's default makes every
listbox selection one mutually-exclusive token. The test changes it; the
application never does. The owner's own click stays on the UAT list to
confirm the wording, not the mechanism.

---

## 4. W-07 — reach every Scoreboard field

**Textbook.** *HCI* 3e ch. 7 treats reachability and observability as
robustness. Microsoft's Windows accessibility guidance adds logical
keyboard traversal, a visible focus indicator, and correct behaviour at
any DPI. My own WO-010 Appendix A **already specified** moving the
viewport on focus and measuring in screen coordinates.

**The gap is not a design gap.** The design was right; I wrote the
handler and never bound it. `_show_focused` appears twice in the file:
the definition and `= None`. My gate measured widget heights, which a
dead handler does not affect — so a correct design, absent code and a
green suite coexisted.

~~~text
ON first layout AND ON every resize
    measure the ACTUAL viewport, not the screen
    overflow = content height > viewport height
    show or hide the scrolling control to match
    keep the action row visible at all times, outside the scrolled area

ON an entry receiving focus, AFTER layout has settled
    measure the entry and the viewport in ONE coordinate system
    IF the entry is clipped at either edge
        scroll the MINIMUM distance that reveals it

ON wheel input anywhere over the scrolled content OR ANY DESCENDANT
    scroll THIS dialog's viewport
    # bind to the entries too: the pointer usually rests on a field,
    # and the shipped version bound only the canvas and its inner frame

SCOPE every wheel binding to this dialog
    # a global binding would scroll whatever else is open
~~~

**Acceptance.**

- Short list and 30-row list; small window and tall window; after a
  resize; at increased Windows DPI.
- Tab and Shift+Tab across **both ends** of the list; after each move the
  focused widget is measured **inside** the viewport.
- Save stays reachable and full height throughout.
- Wheel with the pointer **over an entry** moves the intended viewport.
- Scrollbar appears when rows overflow; a viewport that already fits
  every row is accepted as correct, not failed.
- Every binding asserted to **exist**, because this item is the one that
  proves a measured test can pass over unbound code.
- The audit's display was 617 px; the larger and DPI-scaled
  configurations stay on the verification list.

---

## 5. W-09 — nine gates that accepted their planted faults

**Textbook.** Ammann & Offutt, *Introduction to Software Testing* 2e
§§2.1, 3.2, 9.1.2 — the RIPR chain. A test must **R**each the fault,
**I**nfect the state, **P**ropagate the difference to observable
behaviour, and the oracle must **R**eveal it by asserting on that
behaviour. Each gate below breaks the chain at the last link: it reaches
and infects, and then asserts on something the infection does not reach.

| Planted fault that survived | What the replacement must assert |
| --- | --- |
| Explicit calendar edit ignored | Paste a date distinct from **both** the target date and today; assert the date actually **resolved and written** |
| Preview never renders | Assert the preview's text shows the right date before **and** after a reset; empty must fail |
| Wheel action removed | Generate wheel input **over an entry**; assert the viewport moved, plus the focus-visibility check from §4 |
| Confirmation made unreachable | Drive selection with a dirty worksheet; assert the prompt appeared, the form survived a decline, and the requested goal loaded on accept |
| Draft detector inert on Delete | Invoke Delete on a genuinely edited **new** worksheet; assert the fields are intact **and** the owner was told why |
| Stale goal id retained | Delete the row behind the form, invoke Delete; assert the text survives, edit mode ends, **and the next save takes the new-goal path** |
| Old rows all mapped to HEAVY | Seed **GREEN, YELLOW and RED rows**; assert ids and values preserved and tiers become **HEAVY, MEDIUM, LIGHT respectively** |
| Allowlist accepted a lookalike | Put an unrelated file with the **same basename** as the allowlisted source in scope; assert the exact unexpected path is named |
| Status always prints the default area | Select **two distinct non-default** areas; assert the final visible status names the selected one, on create **and** update |

**The tier mapping deserves its own sentence.** `zones.LEGACY` maps
**GREEN → HEAVY, YELLOW → MEDIUM, RED → LIGHT** — GREEN was the
*hardest* tier, not the easiest. A migration that mapped every old row
to HEAVY would be wrong for YELLOW and RED and **passes my shipped
gate**, which only reads the table definition. Asserting the mapping per
tier is the whole point.

~~~text
FOR each (gate, fault) pair
    run the gate on correct behaviour      -> require PASS
    plant that fault in a DISPOSABLE COPY of the source
    run the same gate                      -> require FAIL,
                                              at the intended assertion
    restore the copy                       -> require PASS
                                              and a byte-identical file
THEN run the whole gate and record the revision and the exact counts
~~~

**Fixture correction.** `SaveNamesTheAreaTest` subclasses
`Batch3RenderTest`, so it **re-runs all four inherited tests** — the four
duplicate executions Codex counted. The class will take the fixture
without inheriting the tests, use the shared Tk harness, and redirect the
database and handoff paths before the app is constructed. The suite count
will fall by four and the new number gets recorded from the gate, not
from arithmetic.

The six gates that already caught their faults stay as regression
evidence.


### 5b. Three source-shaped gates in OTHER files, named by Grok

Grok's Proof 10 arrived in a review written against the **pre-WO-010**
baseline (see §9), so most of it restates work already shipped. One part
is new, correct, and still open: when I replaced the D-03 confirm gate, I
wrote the result gate into a **new file** and left the original
source-shaped gate in place. Two more like it exist. Verified by reading
all three:

| File | Gate | What it reads now | What it must read |
| --- | --- | --- | --- |
| `tests/test_goal_delete_speaks.py` | D-03 confirm | the AST (`ast.parse`, walks for the call) | the string `askyesno` is **handed at runtime** |
| `tests/test_qa_sweep_2026_12_04_gates.py:435` | `test_the_bad_date_dialog_says_what_was_expected` | the AST for *any* dialog mentioning a date | the message the owner is actually shown |
| `tests/test_batch2_doors_and_flags.py:79,115,129` | `_writes_flag` | that an **assignment exists** | the day that would be **inserted** |

**The lesson I am recording against myself.** Replacing a blind gate by
adding a good gate elsewhere does not remove the blind one. The suite
then contains both, the count goes up, and the weak assertion still
reports green. A replacement has to **replace**.

`_writes_flag` is the one I touched during WO-010 — I widened it to
accept the new machine-writer rather than changing what it asserts. That
was the minimum to keep it passing, not the right fix.

---

## 6. W-10 — the redaction gate, and the records

**Textbook.** Sommerville, *Software Engineering* 10e ch. 25 §§25.1,
25.3: a controlled baseline names the exact versions in scope, and every
claim is tied to a defined revision. Paired with Ammann & Offutt §3.2 on
oracles — the scanner's result must describe **its own inputs**.

**Three defects in the shipped gate.**

1. It allowlists by **basename**, so any file anywhere named
   `sentinel_personal_development.py` with three occurrences is accepted.
2. Its file list omits supported text formats such as **YAML**.
3. An unreadable in-scope file is skipped, so an **incomplete scan can
   report clean**.

~~~text
FOR each in-scope committed text artifact AT THE CHOSEN REVISION
    identify it by exact REPOSITORY-RELATIVE path
    read it; find account-name occurrences
    accept ONLY the authorized occurrences at the authorized exact path
    an UNEXPECTED occurrence anywhere         -> report the exact path
    an UNREADABLE in-scope artifact           -> FAIL, never skip
record the revision AND the scan scope beside the measured result
~~~

**Record corrections, each tied to its baseline.**

- Close-out becomes **"37 occurrences removed across 13 committed files
  in `67c0e00..925d365`, 3 functional occurrences retained."** My 49/15
  counted a **gitignored** file and the retained defaults.
- The public-history statement stays a **separate, unquantified** claim:
  the name is gone from the working tree, not from history. No count is
  attached to it, because I have not measured history.
- The three functional path defaults stay under the documented
  exception, pending a separate portability decision. **Codex asked
  whether that call was right: I still think so** — changing where the
  app looks for his books is a behaviour change and was never on this
  defect list — but it is the proprietor's call, not mine, and it is
  filed as such.
- `AGENTS.md` §40–49 still carries the older delegation instructions and
  **conflicts with the review workflow now documented in
  `Development-Workflow.md` §2**. One of them is wrong; the workflow
  section is the proprietor's current order, so the AGENTS text is what
  moves.

**Acceptance.** The gate detects: a synthetic lookalike at a different
path; an unexpected occurrence inside the approved file; a synthetic
YAML occurrence; an unreadable in-scope file. An **untracked** scratch
document leaves a committed-revision scan unchanged. The documented
total is checked against the same versioned inputs that produced it.

---

## 7. Order of work, when authorized

Data integrity and the owner's typing first, then reachability, then the
records.

1. **§1 W-05a** migration atomicity — the only item that can leave his
   database in a state no version intended.
2. **§3 W-11** unsaved-work guard — the only item that still loses his
   typing.
3. **§2 W-05b** duplicate outcome — a crash where a message belongs.
4. **§4 W-07** focus, wheel and resize.
5. **§5 W-09** the nine gates and the Batch-3 fixture.
6. **§6 W-10** gate scope and the records.

**Corrected after review.** The numbered list above and this paragraph
disagreed: the list made the gates step 5, the paragraph said they land
with each item. **The paragraph is the order to follow** and the list is
wrong as written. The gates are not a phase. The listbox-binding
assertion lands with §3, the tier seed with the zone gate, the `NOT NULL`
plant with §2, and the `bind()` assertions with §4. A step 5 that is the
first time those gates exist would repeat exactly what WO-010 did — a
green suite over a dead handler. A fix whose gate cannot fail is not
finished, so no item is closed before its gate exists and has been seen
to go red.

---

## 8. Open questions for Grok

1. **§1** — is refusing goal-linked Planner writes for the rest of the
   run the right response to a missing index, or is a loud report enough?
   Refusing is safer and more disruptive; I argued for it above.
2. **§3** — the reference state must hold the calendar date *and* its
   provenance. Is there a case where a machine write should count as the
   owner's edit, or the reverse?
3. **§3** — is suppressing the selection handler during the restore the
   right cure for the recursion, or should the restore be deferred to an
   idle callback instead?
4. **§2** — the `DO NOTHING` conflict target is scoped to the partial
   index. Should an unrelated `IntegrityError` ever be reported as
   `duplicate`? I say never, and the acceptance check asserts it.
5. **§5** — can you see a way to drive the Goals listbox handler through
   a real event? I could not, in six configurations. If not, the Tcl
   callback plus the owner's UAT is my answer and I want it challenged.
---

## 9. Stage-2 review received against the wrong baseline

A Grok review arrived dated 2026-12-11 and was read in full. **It
reviews the ORIGINAL WO-010 pseudocode, not this document.** Verified
against the source rather than assumed:

| Grok quotes | Current code |
| --- | --- |
| `_delete_goal`'s no-id exit calling `_clear_form()` at `:28596` | That call was **removed** in `b956573` (W-01). The exit now preserves the draft |
| `_on_select` at `:28303` with **no** dirty check | Now at `:28452` **with** the `_draft_in_progress` guard (W-11) |
| "W-01 … is the fix to ship first. It is live on his machine today" | W-01 shipped **yesterday** |

Its other proofs — the required `return` (W-02), the existing
`transaction()` helper (W-04), the provenance flag for every calendar
writer (W-03), `rowcount` over `lastrowid` (W-08), one composed status
write (W-06), keep-newest-and-unlink (W-05) — all describe work already
in `925d365`. Read as **independent confirmation of WO-010's design**,
they are welcome. Read as review of WO-011, they are not responsive to it.

**Two things I take from it anyway.**

1. §5b above — three source-shaped gates it named by file and line. New,
   correct, still open.
2. Its Proof 8 repeats the claim that `_build_goals_panel` "does not
   create a canvas." **It does** — two `tk.Canvas` calls. I corrected
   this once during WO-010 and the correction did not land, so I am
   recording it a second time rather than letting it pass twice.

**WO-011 therefore still has no stage-2 review.** The design review
request in
`Claude AI\Portfolio\boards\WO-011_GROK_DESIGN_REVIEW_REQUEST.md`
needs to go to Grok against **this** document at baseline `925d365`.
Nothing in this file has been implemented.


---

## 10. Stage-2 review, resolved

Grok reviewed this document at `2ae00b0` after matching the five
baseline checks. Every correction below was verified against the source
or by running it before being accepted.

### Accepted, and the design changed

| Correction | Verified how | Where it lands |
| --- | --- | --- |
| My planner `except` is at `:1073`, not `:1157` — that line is the Eisenhower rename | Read both lines | §0, corrected in place |
| `isolation_level == ''`, so a nested `BEGIN` raises and `RELEASE` does not commit the outer transaction; durability is still `:1159` | Measured: `OperationalError: cannot start a transaction within a transaction` | §1 |
| The savepoint must open **before the first detach** — one opened after that `UPDATE` cannot put the link back | Reasoning accepted | §1 |
| Failure must use `ROLLBACK TO` then `RELEASE`. A **bare `ROLLBACK` would undo every migration open since `connect()`**, including the `goal_id` column add | Reasoning accepted | §1 |
| Goal-linked writes must start **closed** and open only after the post-commit read-back matches. A flag that starts open and is closed on the failure path stays open on any path that forgets to set it | Accepted — this is the W-07b shape (a guard that is never reached) | §1 |
| The refusal must **not** be stored in the database; the next launch retries the migration | Accepted | §1 |
| An inverted `WHERE goal_id IS NULL` must be one of the incompatible-definition plants, and `PRAGMA index_list` **cannot see the predicate**; `CREATE UNIQUE INDEX IF NOT EXISTS` treats "name exists" as success | Accepted | §1 acceptance |
| A `rowcount` of anything other than 1 or 0 — **including `-1`** — is a failure, not a duplicate | Accepted | §2 |
| The "other constraint" plant must be a **`NOT NULL` failure**, not a second linked insert. A second linked insert returns `duplicate` by `rowcount` and never raises, so that plant could not fail. Also: `OperationalError` when the index is absent | Accepted — **this was a check that could not fail** | §2 acceptance |
| A machine write updates **only the calendar value and its provenance flag** inside the snapshot. Replacing the whole snapshot would absorb a title the owner had already changed, and the next row switch would discard it silently | Accepted — a real hole in my §3 | §3 |
| The handler's **first line** must return when the selected goal is already the one on the form. That is the loop breaker | Accepted | §3 |
| §4 must assert the widget's own `bind()` result, not that the handler object is non-`None` — asserting non-`None` repeats the W-07b defect | Accepted — **this was a check that could not fail** | §4 |
| The "draft detector" row in §5 already passes against shipped code; the real plants are the **two rows from §3** (edits to a saved goal, and a date-only draft) | Accepted — **a third check that could not fail** | §5 |
| The tier seed must be inserted into the **old table before `init_study_db` runs**, and a gate reading `sqlite_master` for the new `CHECK` still passes an all-`HEAVY` copy | Accepted | §5 |
| §5b's third row named the wrong oracle. Lines 79/115/129 read **assignments to `_user_typed`**, not a day. Line 115 was widened so a call to `_set_day_programmatically` passes **even if that helper stops clearing the flag** | Accepted — and that widening was mine, during WO-010 | §5b |
| §6 must freeze **37 and the 13 paths as literals** for `67c0e00..925d365`, or the expected number is just the scanner's own output | Accepted — an oracle that restates its input | §6 |
| §7's numbered list contradicted its own paragraph | Accepted; the list was wrong | §7, corrected |
| `AGENTS.md` vs `Development-Workflow.md` is a real conflict but **not one of the six defects** — it is the proprietor's text | Accepted | §6, reclassified |

### Where my measurement differs from the review

Grok answered question 5 **"Yes"**: generate `<<ListboxSelect>>` on the
unmapped listbox after `selection_set`, and the binding runs. It is
right that the handler can be driven, and **my stated reason was wrong**
— mapping is not the blocker. But its mechanism does not reproduce here,
and the real cause is narrower. Measured on Python 3.13.5 / Tk, one
listbox per root:

| `exportselection` | action | handler fired |
| --- | --- | --- |
| `True` | `selection_set` only | **no** |
| `True` | `event_generate` only, no selection | **no** |
| `True` | `selection_set` **+** `event_generate` | **YES** |
| `True` | synthetic `<Button-1>` | **no** |
| `False` | all four of the above | **no** |

Four frame arrangements — direct child of a withdrawn root, inside one
packed frame, inside an **unpacked** frame, and inside a canvas
`create_window` frame — **all fired** with `exportselection=True`. So
mapping was never the discriminator, and I was wrong to name it.

**The discriminator is `exportselection=False`**, which the Goals
listbox ships (`:8857` and the panel's own listbox) because Law 6 and the
owner's QA of 2026-07-25 require it. Two consequences:

1. Grok's `<Button-1>` claim does not reproduce on this machine, in
   either configuration.
2. The fix is not to change the widget. The gate sets
   `exportselection=True` on it **for the test only** and restores the
   shipped value in a `finally`. **Verified end to end:** the
   confirmation fired with its real text, the draft survived the
   decline, and the widget returned to `exportselection=0`.

So W-11's gate stops being structural, which is the outcome Grok was
pushing for, by a different route than either of us first described.

### The remaining disagreement, unchanged

Grok could not find a behavioural reproduction of the four surviving
Codex mutations (W-03, W-06, W-09, W-12) either, and supports reading
them as **weak tests over correct behaviour**. It confirms the zone
migration copies through `zones.sql_case()` and the calendar flag is
cleared at `:28420` before the sync — **both verified here.** A failing
scenario from Codex still changes this.

### Score

Grok found **three acceptance checks in this document that could not
fail** (§2's other-constraint plant, §4's non-`None` assertion, §5's
draft-detector row), plus a wrong oracle in §5b and a wrong line number
in §0. That is the second review in a row to find unfalsifiable checks
in a document written specifically to eliminate them. I am recording
that pattern rather than explaining it away: **when I write an
acceptance check, my default assumption should be that it cannot fail
until I have watched it fail.**

---

## 11. Implementation record and the proofs behind each fix

Shipped in `9821c05`. Suite `ran 1293 | failures 0 | errors 0 | skipped 0`,
gate exit 0. Every gate was verified by putting the defect **back**,
watching it go red, restoring, and byte-comparing the file.

### How to read the citations

These are **concept-level** references to standard texts — book and
idea, deliberately **without page or section numbers**, because I am
citing from working knowledge and inventing a page number would be the
same class of error as W-10b. Each is a canonical text a college course
would assign; where the shop has an anchor already in use it is named.

Two of the six are Windows-desktop defects rather than general ones, and
for those the Microsoft-platform text is the one that applies: the
event-driven GUI model, where **nothing happens that was not dispatched
to a registered handler**.

### The six, each with its proof

**W-05a — the migration was not atomic.**
*Proof (Silberschatz, Korth & Sudarshan, "Database System Concepts" —
ACID atomicity and savepoints):* a transaction is all-or-nothing. The
shipped code performed the detach, caught the index failure, and then
fell through to `con.commit()`. Catching an exception is a **normal
exit**, so the commit executed and made half the operation durable —
links removed, no rule installed. Atomicity does not mean "no error was
raised"; it means no partial effect survives. A SAVEPOINT provides the
nested boundary, and `ROLLBACK TO` undoes only to that point —
necessary, because a bare `ROLLBACK` discards every statement since
`connect()`, the `goal_id` column add included. **Measured:** nested
`BEGIN` raises `cannot start a transaction within a transaction`
(`isolation_level == ''`), and `RELEASE` commits nothing.
*Second proof (Meyer, "Object-Oriented Software Construction" — design
by contract):* the postcondition of this migration is "duplicates
detached AND the rule installed". The shipped code could satisfy the
first conjunct alone and still return normally, so it had no enforced
postcondition. The read-back is that postcondition, checked.

**W-05b — the duplicate guard could never fire.**
*Proof (Meyer — command–query separation, and the honest-report
principle):* a query must return the truth about what happened. The
guard asked a **string** whether the database had refused, and SQLite's
message is `UNIQUE constraint failed: planner_tasks.goal_id,
planner_tasks.day` — the index name is never in it (measured, and now
pinned by a test that fails if SQLite ever changes). The authoritative
answer is the DBMS's own affected-row count.
*Second proof (Herlihy & Shavit, "The Art of Multiprocessor
Programming" — check-then-act / TOCTOU):* the `SELECT`-then-`INSERT`
pair has no atomicity between its halves, so two connections both pass
the check and both insert. The invariant has to live where the
serialization does: in the constraint. Losing that race is therefore
**correct behaviour**, and must be reported as "already there", not as a
crash.
*Trap avoided, measured:* on a conflict `rowcount == 0` but
`lastrowid == 1` — the id of the row already present. Reading
`lastrowid` would report a duplicate as a fresh insert, which is
precisely the W-08 error. `_db_exec` returns `lastrowid`, so this
statement deliberately does not use it.

**W-07b — a handler that was never bound.**
*Proof (Petzold, "Programming Windows", Microsoft Press — the message
loop and window procedures):* in an event-driven Windows GUI, code runs
only when a message is **dispatched to a registered handler**. Defining
a procedure creates no path to it. `_show_focused` existed, was correct,
and executed zero times, because nothing ever registered it. This is why
the acceptance check reads the toolkit's own registration (`bind()`) and
then the observable effect — the view moving — rather than the handler
object being non-`None`. **The object was never `None` while the defect
was live**, so that assertion would have been the defect restated as a
test. Verified: 30/30 rows registered, and focusing the last row moves
the canvas from `0.0` to `0.685`.

**W-11b — unsaved work was defined as an empty field.**
*Proof (Meyer — design by contract; and Shneiderman & Plaisant,
"Designing the User Interface" — user control and preventing loss of
work):* the predicate's specification is "the form differs from the
persisted state". The shipped code implemented "a new record has a
non-empty field", which is a *sufficient* condition for one case and not
a *necessary* one for the general case, so it returned `False` for every
edit to an already-saved goal. A dirty check is a comparison against a
reference state; writing it as an emptiness test guarantees the saved
case is unprotected.
*Design consequence:* defaults need no exclusion once a reference
snapshot exists, because the defaults are *in* the snapshot. The first
version had to exclude the calendar box and the area badge, and those
exclusions were exactly what made its gate unfalsifiable.
*Second proof (Petzold — dispatch again):* a machine-written value and a
user-typed value are indistinguishable in the widget's state, so
provenance must be recorded at the moment of writing. Hence the single
machine-writer and its suppress flag, and hence the selection restore
being suppressed rather than deferred — a deferred write re-enters the
same handler.

**W-09b — the zone gate tested the schema, not the data.**
*Proof (Ammann & Offutt, "Introduction to Software Testing" — the RIPR
model: Reach, Infect, Propagate, Reveal):* the old gate **reached** the
migration and read the `CHECK` constraint, but a fault that mapped every
row to `HEAVY` never **propagated** into anything the gate observed, so
nothing was **revealed**. The oracle has to read the rows. Seeding one
row per legacy word and asserting three distinct tiers makes an
all-`HEAVY` mapping detectable, which is the only property that matters.
*Shop note:* `zones.LEGACY` is `GREEN→HEAVY`, `YELLOW→MEDIUM`,
`RED→LIGHT` — GREEN was the *hardest* tier, which is why the rename
happened at all.

**W-10b — the close-out figure was wrong.**
*Proof (Ammann & Offutt — an oracle must be independent of the system
under test):* an expected value computed by the same scanner that
produces the actual value is not an oracle; it is a tautology. The
audited range holds **37 occurrences across 13 files**, and 49/15
counted a gitignored file plus three functional defaults. The figure and
the file count are now literals in the test.

### W-09c — the finding that was not in the six

While planting a fault into the Goals date refusal, the plant's own
search turned up the wording GATE-09 had removed **already present** on
other doors: two more date refusals said only *"Use the format
YYYY-MM-DD."*

*Proof (Shneiderman & Plaisant — error messages must be constructive and
specific; Nielsen's heuristic "help users recognize, diagnose, and
recover from errors"; and Microsoft's own Windows user-experience
guidance on error text):* a refusal that states only that the input is
wrong, without showing a form that works, tells the user he has failed
and leaves him no way forward. Both now carry a worked example.
*Law 11 and Law 5:* a guard that names one path must name every path to
the same data, and a cross-cutting sweep ends with a **static gate**
rather than an intention to be careful. The gate asserts that no dialog
mentions the pattern without filling it in. **Scope marker:** messages
only. Two of those doors accept ISO dates exclusively on purpose, and
loosening what they accept is a separate decision for the proprietor.

### Where the implementation departed from this design

Recorded because a design document that is quietly contradicted by the
code it produced is worse than no design document.

| Design said | What shipped | Why |
| --- | --- | --- |
| §1 cited `study_db.py:1157` as the swallow | The planner `except` is `:1073` | My citation was wrong; Grok caught it. `:1157` is the Eisenhower rename. The defect was real, the line number was not |
| §4 would bind the focus handler on the canvas | Bound per **entry**, with the wheel | Tab moves focus to the entry, and the entry is the widget that knows where it sits |
| §5 the Batch-3 duplication would be fixed by splitting the fixture into a mixin | Folded into **one** class | The split ran `setUpClass` twice and built a second `tk.Tk()` — a second Tcl interpreter — which broke three tests in two files. Fewer classes, not more |
| §5 the loop-breaker gate would click a clean form twice | Clicks an **edited** form | The clean version passed with the loop breaker deleted. Found by removing it |

### The interaction that cost the most, and is worth teaching

Three tests passed in isolation and failed in the full suite, reading
**every Tk variable as `""`**. Nothing raised; the assertions simply
compared against empty strings.

*Cause (Petzold's model again, as Tk implements it):* the application
creates its `StringVar`s with no explicit master, so they attach to
`tkinter._default_root`. Once any earlier test in the suite owns a root,
that default is the **other interpreter** — the widgets display one
variable while the test reads another of the same auto-generated name.
Both fixtures that build their own root now claim the default while they
hold it and hand it back afterwards.

*The lesson, for the record:* a silent empty string is the most
expensive failure mode in a test suite, because it looks like a
disagreement about content when it is actually a disagreement about
which interpreter is being addressed.
