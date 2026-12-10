# Pseudocode BEFORE code — D-01, D-02, D-13 — THIRD DRAFT

**Shop:** Sentinel's Forge · **Item:** Sentinel Personal Development
**Supersedes:** draft 1 (`179a07a`) and draft 2 (`7708381`)
**Status:** D-01 and D-13 **IMPLEMENTED**. D-02 **HELD** — see WO-006.

> **Two drafts were audited and both were rejected.** Draft 1's line
> numbers were copied from a stale note. Draft 2 was audited at
> `7708381` (WO-005) and its two central mechanisms — the dirty-check
> prompt and the shared date resolver — were both shown to make the app
> **worse**. Every finding below was verified by the maintainer against
> this checkout before being accepted.
>
> **This draft is much shorter than draft 2.** That is the result, not a
> compromise. The reviewer's answer to "is a prompt even the right
> instrument?" was no, and he was right.

---

## Why draft 2 had to be thrown away

**1. It would have broken the Goals room on every entry.**
`title_e` is a **`tk.Text`** (`:27594`, `height=3`, `wrap=WORD`), not an
Entry. Draft 2's `CURRENT()` dispatched the title to its Entry branch,
which calls `.get()` with no index — a **`TclError`** on a Text. And
because draft 2 placed the prompt *inside* `_enter_goals_room`'s existing
`except tk.TclError`, that error would have been swallowed and reported
as **"The Goals room did not open"** — every single time the owner opened
the page. A fix that bricks the room it protects.

**2. Its resolver would have regressed a working behaviour.**
`day_e` is **prefilled with today** at `:27937`. Draft 2's resolver
returned at step 2 as soon as `day_e` held a real date — so the prefill
always won and step 4, `carry_day`'s future-target rule, became
**unreachable**. A goal targeted for next June would have filed its step
on today, and the status would have said *"the date you set"* about a
date **the form** set. Draft 2 claimed to preserve `carry_day`'s rule
"exactly" and in fact deleted it.

The flag that distinguishes the two already exists: **`day_e._user_typed`**,
set on `<KeyRelease>` at `:27957`. Draft 2 never consulted it.

**3. Its own prose contradicted its own table** — "twelve controls" above
a table listing thirteen.

**4. `Cancel` was impossible.** `_show_goals` calls `_show_ss("goals")`
at `:14986` *before* `enter_goals_room()` at `:14987`. The page is
already showing; there is nothing to cancel back to.

---

## D-01 — THE FIX IS ONE DELETED LINE

The reviewer's A3 answer, verified three ways:

| Check | Result |
| --- | --- |
| Does any test require the clear? | **No.** `tests/test_goals_one_door.py` requires only the `goals-enter: DECLINED` breadcrumb and `set_status`. |
| Do other callers keep their clear? | **Yes.** `_clear_form()` is called at `:28173` (this one), **`:28346`**, **`:28358`**, **`:28377`**. Removing `:28173` leaves New, Delete and the panel build untouched. |
| Is re-selection already safe? | **Yes.** `_show_goals` (`:14983`) returns early when the page is packed — "Re-selecting the open page keeps the current worksheet." |

```text
ALGORITHM Enter-The-Goals-Room                        // the whole fix
1   REMOVE the _clear_form() call at :28173.
2   LEAVE state["id"] exactly as it is.
2.1     // CRITICAL. Nulling the id without clearing the widgets is how a
2.2     // later Save INSERTs a second copy of what is on screen. Leaving
2.3     // it alone keeps Save an UPDATE, which is what the owner means.
3   KEEP state["view_area"] <- None and KEEP _refresh_list()
3.1     // entry is specified to list goals from every area.
4   KEEP the breadcrumb, but it must stop claiming form=cleared.
5   KEEP the existing try/except TclError guard untouched.

ASSERT no prompt. No dirty check. No snapshot protocol. No
ASSERT Keep/Discard/Cancel. "New" remains the blank-form control, and it
ASSERT already calls _clear_form itself.
```

**Why this is better than draft 2 and not merely smaller.** The owner
crosses this path constantly — **67** `goals-enter` events in the log. A
prompt there is a dialog he did not earn on every entry; one false
positive and he learns to dismiss it by reflex, at which point it is
decoration that costs attention. Deleting the clear removes the harm
without adding a decision.

**Gates owed:**
1. Populate the form, enter the room, assert **every one of the thirteen
   controls still holds its value**. Thirteen assertions — one passing
   does not mean thirteen are wired.
2. Assert `state["id"]` survives entry, so Save stays an UPDATE.
3. Assert New still produces a blank form.
4. Verify by reintroducing: put `_clear_form()` back, confirm gate 1 reds.
5. **The real-screen walk is still owed.** The owner's UAT is the result.

---

## D-02 — `_user_typed` FIRST. No shared resolver yet.

The two-door reading was right. **The unification was wrong**, because
unifying on "whatever `day_e` holds" treats the app's own prefill as the
owner's choice.

```text
ALGORITHM Resolve-The-Planner-Day
INPUT:  day_e (and its _user_typed flag), target_date, today
1   IF _user_typed is set AND normalise(day_e) is a real date
1.1     RETURN (that date, reason = "the date you set")
1.2     // ONLY a typed date outranks the target. The prefill never does.
2   RETURN (carry_day(normalise(target_date), today), reason = ...)
2.1     // carry_day's rule, now genuinely preserved: the target when it
2.2     // is after today, otherwise today.
3   IF day_e was typed but unparseable -> refuse and explain (as :27985 does)

ASSERT the prefill at :27937 must NOT be able to reach step 1.
ASSERT that was draft 2's defect, and it is the one line to get right.
```

**The status strings lie about two things, not one.** Confirmed: the
words *"today's Planner"* are at **`:28321`** and **`:28326`** (the
`set_status(` calls are `:28320` / `:28325`), both inside `if was_new:`,
neither reading the inserted date. And `quadrant_for`
(`lyceum/flow_carry.py:155`) returns **`SCHEDULE`** for a future target
while the same string says **"Do Now"**.

```text
ALGORITHM Report-Where-It-Landed
1   name the DAY that was actually inserted, not "today"
2   name the QUADRANT that was actually written, not "Do Now"
3   if today was substituted, say so  // the button already does, :27982
```

**Do not share one resolver across all six insert sites.** Verified: the
other four `_planner_insert_task` callers — bills `:9032`, planner add
`:26584`, master-task `:28570`, appointments `:28791` — each carry their
own date and have no business reading `day_e`.

**Gates owed:** (a) typed non-today date + Save → planner row matches,
using a **fixed literal**, never `today + 1`; (b) prefill left alone +
future target → row lands on the **target**, proving `carry_day` survived;
(c) status names the real day *and* the real quadrant.

---

## D-13 — NEW. Found by the reviewer; neither of us had recorded it.

**The duplicate guard the button earned does not protect Save.**

| Path | Passes `goal_id`? | Deduped by |
| --- | --- | --- |
| `_add_to_calendar` `:28004` | **Yes** — `goal_id=state["id"]`, the GATE-30 G3 fix: *"file it under the GOAL, not under the text."* | goal identity + day (`:26544`) |
| `_save_goal` carry `:28307` | **No** | **title text** (`:26550`, the `elif`) |

The composed title changes when the action field changes. So **pressing
➕ and then Save can write two planner rows for one goal on one day** —
and GATE-30 G3, which exists precisely to stop that, never fires on the
Save path.

```text
ALGORITHM Close-The-Second-Door
1   the save-path insert at :28307 passes goal_id=state["id"], as the
2   button does at :28004.
3   // one line. It makes the GATE-30 G3 guard apply to both doors.
ASSERT gate: insert via the button, then save, assert ONE row.
```

**This is Law 11 again** — *a guard that names one path must name every
path to the same data.* Third time this law has been the answer today.

---

## Also recorded, not yet scoped

- **`_clear_form` never resets `day_e` or `_user_typed`** (`:28153-28168`).
  A "fresh" form still carries a typed calendar date, and `_sync_calendar_day`
  (`:27949`) will not overwrite it. Real, and **out of scope** while D-01
  is deliberately *not* clearing.
- **`open_study_workspace()` + `_show_study_tab("matrix")`** (`:28271-28272`)
  run inside `if was_new:` — so **every** new-goal save leaves the page,
  even when no step was carried. A separate defect. Draft 2's claim
  "saving navigates" is true for create, **false for edit**.
- **`_load` never writes `now_s`**, so a loaded goal can display the
  previous goal's slider. Not a false-dirty; a stale display.

---

## Order

1. **D-01** — delete one line. Largest harm, smallest change, 67 confirmed.
2. **D-13** — one argument. Closes a data-duplication door.
3. **D-02** — `_user_typed` first, then the two status strings.
4. **D-03** — the unlogged delete, on its own merit.

**Filed:** 2026-12-10, third draft, after two rejected audits.

---

## WO-006 — third audit. D-01 and D-13 cleared; D-02 held.

Verified against the checkout, not taken on the reviewer's word.

**Cleared, and now implemented:**

- **D-01.** `_enter_goals_room` has exactly one caller — `_show_goals`
  at `:14987`, and only when the page is not already packed. The clear is
  not load-bearing. **Implemented:** the `_clear_form()` call is gone, the
  docstring no longer announces "create mode," and the breadcrumb now says
  `form=kept` instead of `form=cleared`.
- **D-13.** One argument. **Implemented:** the carry insert passes
  `goal_id=state["id"]`, which is set at `:28220` before the insert runs.

**Corrections to this file's own draft 3:**

| Claimed | True |
| --- | --- |
| "New (`:28346`)" | **`:28346` is Delete's no-goal-selected clear.** The ＋ New button is **`:28361`**. |
| D-13 gate: "assert ONE row" | **Stricter than the code.** The guard keys on `(goal_id, day)`, so one goal on two days is two tasks and **both rows should survive.** Gate now asserts the guard keys on both columns rather than asserting a row count the code does not promise. |
| "out of scope" for the sticky flag | It sat directly above a resolver that **reads** that flag. Not out of scope for D-02. |

**D-13 is only half closed, and deliberately so.** `_add_to_calendar`
passes `goal_id=state["id"]` at `:28004` — on a goal that has never been
saved that is **`None`**, so the guard's `if goal_id is not None` falls
through to the title check and the row is stored with a null `goal_id`.
Save then inserts the goal and writes a second row under the new id; the
identity check cannot see the null row. **Save-then-＋ dedupes.
＋-then-Save on a brand-new goal still writes two rows.** Recorded as
open rather than patched blind.

**D-02 IS NOT READY. Two faults in draft 3's own algorithm:**

1. **Step 3 is unreachable.** The refuse-on-unparseable branch sits
   *after* step 2's unconditional return. The ＋ button refuses a bad date
   at `:27989`; Save under this resolver would silently ignore
   `"13/40/2026"` and file `carry_day` instead — **the two doors diverging
   again, on the very case the button already handles.**
2. **`_user_typed` is a sticky flag.** Verified: exactly two references in
   the whole app — read at `:27949`, set at `:27958`, **never reset.**
   Not by `_clear_form`, not by `_load`, and the sync's programmatic
   insert does not fire `<KeyRelease>`. So: type a date, press ＋ New, set
   a June target, Save — and Save files the old date because the flag
   still claims the owner typed it.

**That is Law 11 a fourth time today.** The flag's meaning was "the user
typed the date now in the box." It guards one path. New, Delete and
`_load` all replace the form without touching it, so any *second* reader
inherits a lie.

**D-02's precondition, before any resolver ships:** clear `_user_typed`
at the start of `_clear_form`, and in `_load` before `_sync_calendar_day()`
— which also restores today's prefill into `day_e` on New and Delete. And
`_add_to_calendar` must read the flag too, or after a target FocusOut the
two doors agree by accident and disagree the moment the owner saves
without leaving the field.

## One more trap, caught by the gate on itself

The first version of `test_the_breadcrumb_no_longer_claims_a_clear...`
**failed on its own docstring** — the prose explaining the defect contains
the words `form=cleared`. That is the "a text scan matches its own
documentation" trap, which the gate algorithm on file says in capitals to
avoid by PARSING when the question is about code. It had cost this board
four tickets; **this was the fifth, and the gate caught it before the
commit.** The test now reads the `_qlog` call's arguments, not every
string in the function.
