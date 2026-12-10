# Pseudocode BEFORE code — D-01 and D-02, SECOND DRAFT

**Shop:** Sentinel's Forge · **Item:** Sentinel Personal Development
**Register:** `docs/foreman/EISENHOWER_A1_2026-12-10_DEFECTS.md`
**Supersedes:** the first draft of this file, commit `179a07a`
**Status:** DESIGN. No code written. Awaiting a second independent audit.

> **Why there is a second draft.** The first draft was reviewed the same
> day (WO-004) and did not survive. Its line numbers had been copied out
> of punch #21 and never re-read; they pointed at a commentary save and a
> notes title entry. Its D-02 fix targeted a `date.today()` hardcode that
> `carry_day()` had already replaced. Its D-01 fix targeted a trigger
> that is not the one that clears the form.
>
> **This draft was written with the functions open.** Every line number
> below was read in `sentinel_personal_development.py` at commit
> `0db1c00`, not transcribed from a note. Where the reviewer's reading
> and mine differ, both are stated.

---

## D-02 — RESHAPED. Two doors to one table, reading different fields.

The first draft called this "a date accepted then ignored" and blamed a
hardcoded `today`. Both wrong. Here is what the code actually does.

| Path | Reads | Honours the calendar field? |
| --- | --- | --- |
| **`_add_to_calendar`** — the ➕ button, `:27963` | `day_e`, then falls back to `target_e`, then to today **with a `_substituted` flag so the substitution speaks** | **YES.** This path is correct and already carries its GATE-09/10/32 fixes. |
| **`_save_goal`** flow-carry, `:28267` | `target_e` **only**, via `carry_day()` | **NO. It never reads `day_e`.** Verified: zero references in the whole function. |

**So the defect is not a wrong date. It is two handlers writing to
`planner_tasks` from different inputs.** Type a date in the calendar
field and press ➕ and it is honoured. Type the same date and press
**Save** and it is discarded. The owner cannot see which door he used.

**This is Law 11, exactly** — *a guard that names one path must name every
path to the same data.* The same law the study-DB isolation work earned.
It did not occur to me to apply it here, and that is the actual lesson of
this review.

```text
ALGORITHM Resolve-The-Planner-Day             // ONE function, BOTH doors
INPUT:  day_field   (the calendar entry, may be empty)
        target_date (the goal's target date, may be empty)
        today
OUTPUT: the day a planner row lands on, AND why
1   typed <- normalise(day_field)
2   IF typed is a real date
2.1     RETURN (typed, reason = "the date you set")
3   target <- normalise(target_date)
4   IF target is a real date AND target is AFTER today
4.1     RETURN (target, reason = "the goal's target date")
4.2     // this is carry_day's existing rule, preserved exactly.
5   IF day_field was non-empty but unparseable
5.1     RETURN (nothing, reason = explain(day_field))   // caller refuses
6   RETURN (today, reason = "no date given, so today", substituted = TRUE)

ASSERT both _add_to_calendar AND the _save_goal flow-carry call THIS.
ASSERT a fix that corrects only _save_goal leaves two doors that merely
ASSERT agree today, and will drift again the next time one is edited.
```

**The second half of the defect, which the reviewer found and I had
missed entirely.** The status text at `:28320` and `:28326` says
**"today's Planner"** unconditionally:

```text
    "⚔ Carried → Do Now + today's Planner: ..."
```

`carry_day` can legitimately return a future date — so **the app already
files the row correctly and then tells the owner the wrong thing.** A
Law 3 violation on the reporting side rather than the writing side.

```text
ALGORITHM Report-Where-It-Landed
INPUT:  day, reason, substituted
1   IF day is today
1.1     say "today's Planner"
2   ELSE
2.1     say "the Planner for <day>"               // name the actual date
3   IF substituted
3.1     ALSO say that no date was given and today was used
3.2     // the substitution already speaks in _add_to_calendar. The save
3.3     // path must speak too, or the two doors differ in honesty as
3.4     // well as in behaviour.
```

**Gates owed (two, not one):**
1. Set the calendar field to a fixed non-today date, press **Save**,
   assert the planner row's `day` equals it. *This gate fails today.*
2. Assert the status string names the row's real date. Verify by
   reintroducing: hardcode "today's" and confirm the gate goes red.

**A fixed literal date, never `today + 1`** — a relative date passes at
midnight for the wrong reason.

---

## D-01 — CONFIRMED, more frequent than filed, and my trigger was wrong.

The first draft designed around a gate-to-gate switch. That is not the
path. Read `:14983`:

```text
    def _show_goals():
        if ss_frames["goals"].winfo_manager() == "pack":
            return  # Re-selecting the open page keeps the current worksheet.
        _show_ss("goals")
        enter_goals_room()
```

**Re-selecting the open page is already safe.** The loss happens on
*re-entry*: `_enter_goals_room` (`:28170`) calls `_clear_form` (`:28153`)
unconditionally, so leaving the Goals page for any other page and coming
back wipes the worksheet.

**The log settles it: 67 `goals-enter` events, every one `form=cleared`.**
Not a gate-switch defect — **an every-entry defect.**

`_clear_form` resets **twelve** controls, which is the other thing the
first draft got wrong by writing "each field … current text":

| Kind | Controls |
| --- | --- |
| Text widgets (5) | `why_t` `obstacles_t` `skills_t` `people_t` `action_t` |
| Entry (2) | title (via `_set_title`) · `target_e` |
| Menus (2) | `area_var` → first area · `status_var` → `"active"` |
| Scales (4) | `progress_s`→0 · `baseline_s`→1 · `target_s`→10 · `now_s`→1 |

A design that only compares the five Texts loses a changed date, a
changed life area, a changed status and four changed scales **silently** —
the same defect, narrowed. The reviewer is right to call that out.

```text
ALGORITHM Enter-The-Goals-Room               // replaces the bare _clear_form
1   IF a worksheet is on screen AND IS-DIRTY(it)
1.1     ASK: "Keep your unsaved worksheet, or start a fresh one?"
1.2     CASE
1.2.1       Keep    -> leave the form exactly as it is, refresh the list
1.2.1.1                only, and RETURN
1.2.2       Discard -> BREADCRUMB every field that had content, then clear
1.2.3       Cancel  -> RETURN without entering
2   _clear_form() as today
3   BREADCRUMB "goals-enter: form=cleared" as today
4   // note: state["view_area"] is None here, so there is NO destination
5   // gate name to put in the prompt. The first draft's wording
6   // ("open <Mental>?") cannot be produced on this path. Word the
7   // question about the WORKSHEET, not about a destination.

SUBROUTINE IS-DIRTY(worksheet)
S1  FOR each of the TWELVE controls above
S1.1    IF CURRENT(control) != BASELINE(control)
S1.1.1      RETURN true
S2  RETURN false

SUBROUTINE CURRENT(control)                  // normalise ONCE, here
C1  IF control is a Text   -> control.get("1.0", END).strip()
C1.1    // .strip() is NOT cosmetic. Text.get always returns a trailing
C1.2    // newline and _save_goal stores .strip()ed values. Comparing a
C1.3    // raw widget read against a stored baseline reports a freshly
C1.4    // LOADED form as dirty, and the prompt then fires on every exit.
C1.5    // This is the failure the reviewer predicted; it is avoided by
C1.6    // normalising in ONE place that both sides call.
C2  IF control is an Entry -> control.get().strip()
C3  IF control is a Var    -> control.get()
C4  IF control is a Scale  -> control.get()

PROCEDURE SNAPSHOT-BASELINE()
P1  baseline <- { control: CURRENT(control) for all twelve }
P2  CALL THIS at the END of _clear_form, at the END of _load, and at the
P3  END of a successful _save_goal.
P4  // miss the save and the second exit after saving prompts about
P5  // nothing. Miss the clear and a blank form reads as dirty.
P6  // Snapshot through CURRENT so both sides are normalised identically.
```

**One thing the reviewer flagged that changes the menu of choices.**
`_save_goal` calls `open_study_workspace()` and `_show_study_tab("matrix")`
at `:28272`. **Saving navigates the owner to the Matrix.** So the first
draft's "Save, then switch" would take him somewhere he did not ask to
go. The prompt above therefore offers **Keep / Discard / Cancel** and
*not* Save — keeping the form intact is the non-destructive answer, and
the owner can press Save himself when he means to.

**Tk traps that apply** (Law 6, checked against the real code):
- **Dialog parenting** — the prompt gets `parent=` the study window, or it
  opens behind the workspace and reads as a frozen app. Already on the board.
- **No `grab_set`** — a modal grab freezes the floating toolbar.
- **`_enter_goals_room` already catches `TclError` and speaks its decline.**
  The new prompt must sit INSIDE that guard or a Tk failure during the
  prompt becomes a silent return — reintroducing Law 3 while fixing Law 3.

**Gates owed:**
1. Populate a field, enter the room, assert the clear was **intercepted**.
2. Load a goal, change nothing, enter the room, assert **no prompt** —
   the regression that makes the fix worse than the defect.
3. Change only `target_e`, then only a scale, then only `area_var` —
   assert each is detected. Three separate assertions, because one
   passing does not mean twelve are wired.
4. **The real-screen walk is still owed.** A headless probe passing here
   has coexisted with real clicks failing. The owner's UAT is the result.

---

## Order — REVISED, the reviewer's correction accepted

The first draft put **D-03 first**, arguing it restored the
instrumentation the others are verified with. **That argument is
backwards and I accept the correction.** D-01 is verified by whether the
clear is intercepted; D-02 by the planner row's `day`. Neither needs a
goal-delete breadcrumb to be testable. I reasoned from a conclusion.

1. **D-01** — it throws away typed work on every entry to the page. 67
   confirmed clears in the log. Largest harm, and nothing blocks it.
2. **D-02** — unify both doors on one resolver, then make the status text
   name the real date.
3. **D-03** — still worth doing on its own merit: an unlogged destroy
   already cost 40 minutes. Not a prerequisite for anything.

**Filed:** 2026-12-10, second draft, BEFORE implementation.
