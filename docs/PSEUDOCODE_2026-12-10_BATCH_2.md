# Pseudocode BEFORE code — BATCH 2, the five that remain codeable

**Shop:** Sentinel's Forge · **Item:** Sentinel Personal Development
**Register:** `docs/foreman/EISENHOWER_A1_2026-12-10_DEFECTS.md`
**Head when written:** `b980830`
**Status:** DESIGN, **revised after WO-007 audit.** No code written.

> **Scope of this batch: only what the shop writes code for.** D-04
> (GATE-30 G1) is excluded on purpose — its deliverable is a
> *reproduction*, not a fix, and no code should be written for a
> data-loss path nobody has reproduced. D-10 needs the proprietor's
> answer, not a diff. D-11/D-12 are branches needing a human click.
> D-07/D-08/D-09 stay in DEFER.
>
> **Two of my three previous drafts were rejected by audit.** Draft 2
> would have bricked the Goals room; draft 3's resolver had an
> unreachable branch and rested on a flag that is never reset. Assume
> this draft is also wrong somewhere and read it that way.
> **Every line number below was read at `b980830`, not transcribed.**

---

## THE BATCH, Eisenhower-ordered by harm

### 🔴 DO NOW

| # | ID | Defect |
| --- | --- | --- |
| **1** | **D-02a** | `_user_typed` is never reset — a stale flag makes a later Save file a date the owner did not choose. **Precondition for #2, and a live defect on its own.** |
| **2** | **D-02b** | Save ignores the calendar field; the status strings name the wrong day *and* the wrong quadrant. |
| **3** | **D-13b** | ➕-then-Save on a never-saved goal writes two planner rows for one goal on one day. |
| **4** | **D-03** | Deleting a goal destroys a row and its dependents with no trace in the log. |

### 🟡 DELEGATE

| # | ID | Defect |
| --- | --- | --- |
| **5** | **D-06** | A fresh `memory_cards` table is born with the pre-QA-19 tier vocabulary. |

---

## 1 — D-02a · the sticky flag

**Verified at `b980830`:** `day_e._user_typed` has **exactly two
references** in 31,700 lines — read at `:27949`, set at `:27958`. Nothing
ever clears it. `_clear_form` (`:28153`) does not. `_load` does not. The
sync's own `day_e.insert` at `:27955` does not fire `<KeyRelease>`.

**Also verified:** `_clear_form` **never touches `day_e` at all.** So a
"fresh" form keeps the previous goal's calendar date *and* the flag that
claims the owner typed it.

```text
ALGORITHM Reset-The-Calendar-Field          // inside _clear_form
1   day_e.delete(0, END)
2   day_e.insert(0, today)                  // matches construction, :27937
3   day_e._user_typed <- False
3.1     // the flag's MEANING is "the date now in this box was typed by
3.2     // the owner". Replacing the box's contents without clearing the
3.3     // flag leaves the meaning false while the flag reads true.
4   // Law 11, fourth instance today: this flag guards ONE path (the
5   // sync). New, Delete and the panel build all replace the form and
6   // none of them touched it.

ALGORITHM Reset-On-Load                      // inside _load
L1  day_e._user_typed <- False
L2  THEN call _sync_calendar_day()           // ORDER MATTERS
L2.1    // sync returns early at :27949 when the flag is set. Clearing
L2.2    // AFTER the sync would leave the loaded goal's calendar field
L2.3    // showing the PREVIOUS goal's date. Clear first, then sync.

ASSERT after this change, grep for _user_typed returns FOUR sites:
ASSERT one reader, one setter, two resetters. Fewer means a path was missed.
```

**Gate owed:** a static gate asserting `_clear_form` writes
`_user_typed` and that `_load` writes it *before* its
`_sync_calendar_day()` call. Verified by reintroducing: remove either
reset, confirm red.

---

## 2 — D-02b · one resolver, and a refuse branch that can run

**Draft 3's resolver was rejected for two faults, both confirmed:** its
refuse branch sat *after* an unconditional return (dead code), and it
treated `day_e`'s **prefill** (`:27937`, today) as the owner's choice,
which made `carry_day`'s future-target rule unreachable.

**The two doors, verified:**

| Door | Line | Reads |
| --- | --- | --- |
| ➕ button `_add_to_calendar` | `:27963` | `day_e` → `target_e` → today, and **refuses a bad date** at `:27989` |
| Save carry | `:28267` | `target_e` only, via `carry_day`. **Never reads `day_e`.** |

```text
ALGORITHM Resolve-The-Planner-Day            // BOTH doors call this
INPUT:  day_e (with its _user_typed flag), target_e, today
OUTPUT: (day, reason) or REFUSE
1   IF _user_typed is set AND day_e is non-empty
1.1     d <- normalise(day_e)
1.2     IF d is a real date
1.2.1       RETURN (d, "the date you set")
1.3     RETURN REFUSE with explain(day_e)
1.3.1       // INSIDE the typed branch, so it is REACHABLE. This is the
1.3.2       // exact fault that failed draft 3: the button already
1.3.3       // refuses "13/40/2026" at :27989 and Save must not quietly
1.3.4       // file carry_day instead. Two doors, one answer.
2   RETURN (carry_day(normalise(target_e), today), "the goal's target date")
2.1     // the PREFILL can only reach here, never step 1, because step 1
2.2     // requires _user_typed. That is the whole correction, and #1 is
2.3     // what makes the flag trustworthy enough to gate on.

ASSERT the only path to step 1 is a flag set by <KeyRelease>.
ASSERT carry_day's rule survives: target when after today, else today.
```

**Do NOT share this with the other four insert sites.** Verified: bills
`:9032`, planner add `:26584`, master-task `:28570`, appointments
`:28791` each carry their own date and must not read `day_e`.

**The status strings lie about two things.** Verified: the words
*"today's Planner"* are at `:28321` and `:28326`, both inside
`if was_new:`, neither reading the inserted date. And `quadrant_for`
(`lyceum/flow_carry.py:155`) returns **`SCHEDULE`** for a future target
while the same sentence says **"Do Now"**.

```text
ALGORITHM Report-Where-It-Landed
1   name the DAY actually inserted — "today's Planner" only when it IS today
2   name the QUADRANT actually written — not a hardcoded "Do Now"
3   IF today was substituted, say so        // the button already does, :27982
```

**Gates owed:** (a) typed non-today date + Save → planner row matches,
using a **fixed literal**, never `today + 1`; (b) **prefill untouched** +
future target → row lands on the **target**, proving `carry_day` survived
and step 1 was not reachable; (c) typed garbage + Save → **refused**, not
silently re-dated; (d) status names the real day and the real quadrant.

---

## 3 — D-13b · the hole this morning's fix left open, on purpose

**Verified mechanism.** `_add_to_calendar` passes `goal_id=state["id"]`
at `:28004`. On a goal that has never been saved that is **`None`**, so
the guard's `if goal_id is not None` (`:26544`) falls through to the title
check and the row is stored with a **null `goal_id`**. Save then inserts
the goal (`:28220`) and, with this morning's D-13 fix, writes a second
row under the new id — and the identity check cannot see the null row.
**Save-then-➕ dedupes. ➕-then-Save on a new goal does not.**

```text
ALGORITHM Close-The-Unsaved-Door             // the shop's own Law 3 pattern
1   // in _add_to_calendar, BEFORE any insert:
2   IF state["id"] IS None
2.1     BREADCRUMB "ftb-calendar: refused, goal not saved yet"
2.2     TELL the owner: "Save the goal first — then its calendar step can
2.2.1        be filed under it."
2.3     RETURN refused
3   proceed as today

ASSERT this is a DECLINE THAT SPEAKS, not a silent guard.
```

**I am not certain this is the right shape and the audit should settle
it.** The alternative is for the button to **save the goal first** and
then file the step, which costs the owner no step at all. I chose the
refusal because saving on his behalf from a *calendar* button is a
side effect he did not ask for — and `_save_goal` also opens the Matrix
(`:28271-28272`), so "save quietly" is not quiet. **If the auditor thinks
save-first is better, say so and I will take it.**

**Gates owed:** (a) ➕ on an unsaved goal → refused, breadcrumbed, nothing
written; (b) same goal, same day, both doors → **one** row; (c) same goal,
**two different days** → **two** rows, because the guard keys on
`(goal_id, day)` and that is correct behaviour, not a defect.

---

## 4 — D-03 · read the row before destroying it

**Verified at `b980830`:** `DELETE FROM goals WHERE id=?` at `:28387` is
the app's only destructive statement against that table. **Zero `_qlog`
calls anywhere in the handler.** It confirms with the bare string
*"Delete this goal?"* — which does not name the goal either.

`goal_checkins` carries `goal_id` (`:27789`, `:27827`), so the orphan
count is available before the delete.

```text
ALGORITHM Delete-A-Goal
1   IF state["id"] is None
1.1     // existing GATE-32 P2 behaviour: clear the form and SAY SO.
1.2     BREADCRUMB "goal-delete: refused, nothing selected"
1.3     keep the existing status line, RETURN
2   READ title and life_area for state["id"]      // BEFORE the delete
2.1     // you cannot breadcrumb what you have already destroyed.
2.2     // THIS ORDERING IS THE FIX.
3   COUNT goal_checkins WHERE goal_id = state["id"]
3.1     // 48 orphans once survived a delete nobody could account for and
3.2     // cost 40 minutes. Counting BEFORE means it is never a mystery.
4   CONFIRM naming the title AND the dependent count
4.1     // "Delete this goal?" names nothing. The owner deserves to see
4.2     // which goal and what goes with it.
5   IF declined
5.1     BREADCRUMB "goal-delete: declined by owner" + id + title
5.2     RETURN
6   DELETE the row
7   IF the delete raised
7.1     BREADCRUMB "goal-delete: FAILED" + id + the error
7.2     keep the existing showerror, RETURN
8   BREADCRUMB "goal-delete: committed" + id + title + area + orphan count
9   TELL the owner what was deleted, BY NAME
10  _clear_form(); _refresh_list()                 // as today

ASSERT every one of the five exits breadcrumbs. A silent return is the defect.
```

**Note, deliberately out of scope.** The orphaned `goal_checkins` are
**not deleted** here. Whether a goal's history should die with it is a
*data* decision belonging to the proprietor, not a bug to be fixed in
passing. This design only makes the orphaning **visible**.

**Gates owed:** (a) delete a seeded goal → a matching `committed`
breadcrumb with the orphan count; (b) refuse with no selection → a
`refused` breadcrumb; (c) the read happens before the delete — assert
ordering, not just presence. Verified by removing the step-8 breadcrumb
and confirming red.

---

## 5 — D-06 · delegable · a fresh table born in the old vocabulary

**Verified:** `lyceum/db/study_db.py:800` emits
`zone TEXT NOT NULL DEFAULT 'GREEN'` with
`CHECK (zone IN ('GREEN','YELLOW','RED'))` for **`memory_cards`**. The
migration at `:1283` repairs it, and `needs_rebuild` detects the old
shape by testing `"'GREEN'" in row[0]`.

`lyceum/grid_cards.py:87` is **already** `DEFAULT 'HEAVY'` /
`CHECK (zone IN ('LIGHT','MEDIUM','HEAVY'))`. A fresh grid is unaffected.

```text
ALGORITHM Fix-The-Fresh-Schema
1   change :800-801 to the current vocabulary, matching grid_cards.py:87
2   // CHECK THIS BEFORE SHIPPING: needs_rebuild() keys on the literal
3   // "'GREEN'" appearing in the STORED schema SQL. After the change a
4   // fresh database no longer matches, which is correct — there is
5   // nothing to rebuild. An EXISTING old database still matches and is
6   // still repaired. Confirm both directions on real files.
ASSERT a brand-new database accepts 'HEAVY' and rejects 'GREEN'.
ASSERT an old database still migrates.
```

---

## Order, and the reasoning stated so it can be attacked

**1 before 2**, because #2 gates on a flag that #1 makes trustworthy —
and #1 is a live defect by itself. **3 before 4**, because #3 writes
duplicate rows into a planner the owner reads, while #4 is forensic
blindness on a path he uses rarely. **5 last**, latent and self-healing.

**This ordering is a claim, not a fact.** My last ordering argument was
backwards and an auditor caught it. If the harm ranking is wrong, say so.

**Filed:** 2026-12-10, before implementation, for audit.

---

# WO-007 AUDIT — D-03 REBUILT, three others amended

Verified against the checkout, not accepted on the reviewer's word.

## The finding that matters: D-03 was BACKWARDS

My design counted `goal_checkins` as **orphans that survive** a delete
and said so in the breadcrumb. **Verified at `study_db.py:755`:**

```sql
FOREIGN KEY (goal_id) REFERENCES goals(id) ON DELETE CASCADE
```

and `connect()` sets `PRAGMA foreign_keys = ON` at **`:1371`**. So the
check-ins are **DELETED WITH THE GOAL, by design** — that cascade is what
GATE-07 added, because leaving them behind let a new goal inherit a dead
goal's history through rowid reuse.

**The rows that actually survive are in `planner_tasks`.** Verified at
`:252`: `goal_id INTEGER DEFAULT NULL` — **declared with no FOREIGN KEY
clause at all.** Those rows stay, still pointing at an id that no longer
exists.

**So my breadcrumb would have counted the wrong table, called a
cascade-delete an orphaning, and presented a destruction as a survival —
a false warning in a confirm dialog on a destructive button.**

**Law 11, FIFTH instance today, and it was inside the very fix I was
writing.** The delete path has two dependent tables. I named one, and I
named the one the database already handles.

```text
ALGORITHM Delete-A-Goal                              // REBUILT
1   IF state["id"] is None
1.1     BREADCRUMB "goal-delete: refused, nothing selected"
1.2     keep the existing GATE-32 P2 status line, RETURN
2   READ title and life_area for state["id"]
2.1     IF no row came back
2.1.1       BREADCRUMB "goal-delete: refused, id not in the table"
2.1.2       TELL the owner the goal is already gone, RETURN
2.1.3       // the exit I had MISSED. Without it the handler reports a
2.1.4       // commit for a goal that was already deleted.
3   doomed   <- COUNT goal_checkins  WHERE goal_id = id   // CASCADE-DELETED
4   stranded <- COUNT planner_tasks  WHERE goal_id = id   // THESE SURVIVE
5   CONFIRM naming the title, and stating BOTH honestly:
5.1     "<title>" will be deleted, with its <doomed> check-ins.
5.2     <stranded> planner task(s) will remain and no longer point at it.
5.3     // a count of check-ins presented as survivors is a FALSE warning.
5.4     // a count of planner rows left unsaid hides the real residue.
6   IF declined -> BREADCRUMB "goal-delete: declined" + id + title, RETURN
7   DELETE the row
8   IF it raised -> BREADCRUMB "goal-delete: FAILED" + id + error,
8.1                 keep the existing showerror, RETURN
9   BREADCRUMB "goal-delete: committed" + id + title + area
9.1               + "checkins_cascaded=" + doomed
9.2               + "planner_rows_stranded=" + stranded
10  TELL the owner what was deleted, by name
11  _clear_form(); _refresh_list()

ASSERT FIVE exits, each breadcrumbed: nothing selected · id not in the
ASSERT table · declined · delete raised · committed.
```

**K3 withdrawn.** I had proposed leaving the check-ins alone as "the
owner's data decision." There is nothing to leave — the schema already
deletes them, and turning the cascade off would reopen the rowid-reuse
bug GATE-07 closed. The honest action is to **say** what the cascade
does, not to second-guess it.

**One thing the record and the schema disagree about, flagged not
resolved.** The register cites "48 orphaned `goal_checkins`" surviving a
delete nobody could account for. With this cascade live, a normal delete
cannot produce that. Those rows either predate the cascade or were
written through a path that did not have the pragma on. **Worth
explaining before D-04 is reproduced — it may be the same incident.**

## D-02b — the resolver must report the fallback, not just the day

**TRUE on both draft faults** (refuse branch reachable, prefill cannot
reach step 1). But step 2's reason string is still wrong: it always says
*"the goal's target date"*, and `carry_day` (`flow_carry.py:165-168`)
returns **today** when the target is empty, unparseable, or not after
today. An empty target and a target of today give the same answer, so the
caller cannot tell them apart after the return. The ➕ button already
tracks this at `:27983` and says so at `:28018`.

```text
2   d <- carry_day(normalise(target_e), today)
2.1 IF d == today AND normalise(target_e) is not today
2.1.1   RETURN (d, "no usable target date, so today", substituted = TRUE)
2.2 RETURN (d, "the goal's target date", substituted = FALSE)
ASSERT a shared resolver that cannot distinguish these will make BOTH
ASSERT doors describe a fallback as the owner's own choice.
```

## D-13b — placement corrected

The refusal goes **after** the existing *"Add a plan-of-action step
first"* return at **`:27966`**. Placed before it, a new goal with an
empty plan is told to save — the wrong instruction for the actual fault.

## K5 — MY LINE NUMBERS DRIFTED AGAIN, AND I CAUSED IT

| I wrote | Actually at HEAD |
| --- | --- |
| carry read at `:28267` | **`:28320`** (`:28267` is a `set_status` call) |
| goal INSERT at `:28220` | **`:28234`**, id stored at **`:28240`** |
| Matrix opens `:28271-28272` | **`:28292-28293`** |
| "today's Planner" at `:28321/:28326` | **`:28354`** and **`:28359`** |

**Every one verified; every one mine.** The cause is specific and worth
recording: **this morning's own commit added ~35 lines above them** — the
D-01 docstring and the D-13 comment block — and I carried numbers forward
from reads taken *before my own edit*. Third instance of paperwork drift
in one session, and the first one I generated by editing the file I was
citing.

**The rule this earns: re-read every line number after your own commit,
not before it.**

**Also corrected:** "a stale flag makes a later Save file a date the owner
did not choose" is true **only after D-02b**. Save does not read the flag
today. The live harm is the calendar box and the ➕ button.

## Cleared unchanged

**J1** reset points complete · **J2** clear-then-sync order right, and
resetting `day_e` in `_clear_form` matches what that function already
does to every other field · **J3** both draft-3 faults closed · **J6**
`needs_rebuild` correct in both directions (predicate reads
`sqlite_master`, not the source file) · **K1** the ordering is sound ·
**K2** name the goal in the confirm — *"you cannot confirm a destruction
you cannot identify."*

**Ready to implement:** D-02a · D-13b (behind the step check) · D-03 as
rebuilt above · D-02b once the resolver reports substitution and the
status lines are taken from `:28354`/`:28359`. **D-06 not taken this
pass.**
