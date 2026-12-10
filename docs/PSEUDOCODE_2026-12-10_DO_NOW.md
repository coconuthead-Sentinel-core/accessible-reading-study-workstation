# Pseudocode BEFORE code — the three DO NOW defects (D-01, D-02, D-03)

**Shop:** Sentinel's Forge · **Item:** Sentinel Personal Development
**Register:** `docs/foreman/EISENHOWER_A1_2026-12-10_DEFECTS.md`
**Status:** DESIGN. No code written yet.

> **Where this sits in the lifecycle — and why it is different from the
> December 3 file.** `PSEUDOCODE_2026-12-03_QA_FIXES.md` carries an
> honest note admitting it was written *after* its code, and is
> therefore documentation rather than design. **This file is the other
> thing.** Nothing here has been implemented. `classroom-code` asks for
> pseudocode before code; this is the shop doing it in the right order
> for once, and it is offered for review BEFORE it becomes a diff.

---

## D-03 — a destructive statement that leaves no trace

Taken first ON PURPOSE, and not because it is the worst. It is the one
that **blinds the shop while the other two are being fixed.** Law 1 says
read the breadcrumbs before diagnosing. There are none on this table, so
every later fix would be unverifiable. Cheapest fix, highest leverage.

```text
ALGORITHM Delete-A-Goal
INPUT:  goal_id, chosen by the user in the Goals room
OUTPUT: the row is gone, and the record says so
1   READ the row BEFORE deleting it
1.1     // you cannot breadcrumb what you have already destroyed.
1.2     // this ordering is the whole fix.
1.3     IF the row does not exist
1.3.1       BREADCRUMB "goal-delete: refused, no such id" + goal_id
1.3.2       TELL the user on the status line        // Law 3
1.3.3       RETURN refused
2   COUNT the dependent rows that will be orphaned
2.1     // goal_checkins carries goal_id. 48 orphans once survived a
2.2     // delete nobody could account for. COUNT them before, or the
2.3     // same 40 minutes gets spent again.
3   CONFIRM with the user, naming the title AND the dependent count
4   IF the user declines
4.1     BREADCRUMB "goal-delete: declined by user" + goal_id
4.2     RETURN cancelled
5   DELETE the row
6   BREADCRUMB "goal-delete: committed" + goal_id + title + life_area
6.1                                    + orphaned_checkins count
7   TELL the user what was deleted, by name
8   RETURN deleted

ASSERT every exit path above breadcrumbs. A silent return is the defect.
```

**Gate owed:** a headless test that deletes a seeded goal and asserts a
matching line reached the breadcrumb log — **and** a second that
refuses a bad id and asserts the refusal was logged too. Verified by
reintroducing the defect: remove the BREADCRUMB at step 6, confirm the
gate goes red.

---

## D-02 — a date accepted, then ignored

Root cause is already located, so this is design for a **known** fault,
not a hunt.

| | |
| --- | --- |
| `_add_to_calendar` ~`:25058` | **INNOCENT.** Reads the field, validates, inserts with it. |
| flow-carry path ~`:25259` | **GUILTY.** Hardcodes `today = date.today()` and inserts the goal's next step on today, ignoring the field entirely. |

```text
ALGORITHM Carry-The-Next-Step-Forward
INPUT:  goal, and the date the user typed (may be empty)
OUTPUT: a planner row on the date the USER chose
1   chosen <- the date entry's current text
2   IF chosen is empty
2.1     day <- today                    // a default, deliberately
2.2     BREADCRUMB "flow-carry: no date given, defaulting to today"
3   ELSE
3.1     IF chosen does not parse as a real date
3.1.1       BREADCRUMB "flow-carry: unparseable date" + chosen
3.1.2       TELL the user, and DO NOT silently substitute today
3.1.3       RETURN refused              // Law 3: never quietly correct
3.2     day <- chosen
4   INSERT the planner row with day
5   BREADCRUMB "flow-carry: planner row on" + day
6   RETURN day

ASSERT today is reachable ONLY from step 2. If today can be reached
ASSERT from any other branch, the defect has not been fixed -- it has
ASSERT been narrowed, which is how it survived two field reports.
```

**Note on scope.** The entry point must now **pass the chosen date
down**. A fix that only edits `:25259` and leaves the caller sending
nothing has changed where the bug lives, not whether it bites.

**Gate owed:** set the field to a date that is NOT today, save, assert
the planner row's `day` equals that date. The gate must use a fixed
non-today value, never `today + 1`, or it will pass at midnight for the
wrong reason.

---

## D-01 — leaving a gate silently discards unsaved work

The worst defect on the board. Also the one where the **wrong fix does
real harm**: a dialog on every gate click, including the 99% of clicks
with nothing to lose, trains the user to dismiss it — and then it is
decoration that costs attention. So the design turns on one question.

```text
ALGORITHM Leave-A-Gate
INPUT:  the gate being left, the gate being opened
OUTPUT: either a clean switch, or the user's informed choice
1   dirty <- IS-DIRTY(the worksheet now on screen)
2   IF NOT dirty
2.1     switch gates immediately, no prompt
2.2     // the common case must stay frictionless, or the prompt in
2.3     // step 3 becomes noise the user clicks through by reflex.
2.4     RETURN switched
3   ASK the user, naming the gate they are LEAVING:
3.1     "Save your <Financial> worksheet before opening <Mental>?"
3.2     // name both. "Unsaved changes" does not say WHICH room.
4   CASE the answer
4.1     Save      -> commit the worksheet, THEN switch
4.2     Discard   -> BREADCRUMB what was discarded, then switch
4.2.1                // the breadcrumb is not optional. D-03's lesson.
4.3     Cancel    -> stay exactly where we are, change nothing
5   RETURN

SUBROUTINE IS-DIRTY(worksheet)
S1  FOR each field the worksheet owns
S1.1    IF field's current text != the text last loaded or saved
S1.1.1      RETURN true
S2  RETURN false
S3  // compare against the LOADED baseline, not against empty.
S4  // comparing against empty reports every populated form as dirty
S5  // and lands us back at a prompt on every click.

ASSERT the baseline is captured at load AND refreshed at each save,
ASSERT or the second switch after a save prompts about nothing.
```

**Tk traps that apply here** (Law 6, checked deliberately):

- **State lifetime.** The baseline belongs to the worksheet widget. If
  it outlives its window it is a memory, not a state — every consumer
  verifies `winfo_exists()` first.
- **Dialog parenting.** The prompt gets `parent=` the gate window, or it
  opens BEHIND the workspace and reads as a frozen app. This exact shape
  is already on the punch board.
- **No `grab_set`.** A modal grab freezes the floating toolbar.

**Gate owed:** headless — type into a field, request a gate switch,
assert the switch was *intercepted*; then assert a clean worksheet
switches with no interception. **The real-screen walk is still owed
after that**: a headless probe passing here has coexisted with real
clicks failing before, and the owner's UAT is the lab result.

---

## Order, and why

1. **D-03** — restores the instrumentation the other two are verified with.
2. **D-02** — root cause known, gate specified, no discovery needed.
3. **D-01** — largest harm, largest design surface, and the only one
   whose fix can make the app worse if the dirty-check is wrong.

**Filed:** 2026-12-10, BEFORE implementation, for independent review.
