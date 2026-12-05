# QA Sweep — 2026-12-05 gates (engineering record)

**Scope:** ⏱ Time Check / ⏱ Winner's Time Log, 🪞 After-Action Review,
🎯 Lead/Lag. Continues the numbering from `QA_SWEEP_2026-12-04_GATES.md`.

**Privacy note.** This repository is **public**. This file is the engineering
mirror only: defects, mechanisms, pseudocode and gates. Owner log content,
reflection text, health entries and schedule detail stay in the local board and
are deliberately not reproduced here.

**Rule in force:** walk and log. Nothing fixed except a true blocker (GATE-16).

---

## GATE-16 — An unanswered recurring popup swallowed every later interval ✅ FIXED `598f5eb`

The 20-minute check-in fired on schedule for 1h25m with no visible effect. Not
the scheduler: the already-open guard in `_time_audit_prompt` rescheduled and
returned silently whenever the popup handle was still alive.

```
WRONG
    if popup exists and popup.alive:
        reschedule(interval)
        return                      # no beep, no change, no error

RIGHT
    if popup exists and popup.alive:
        backlog ← backlog + 1
        beep()
        popup.deiconify(); popup.lift()
        popup.title = "… — {backlog} interval(s) unlogged"
        reschedule(interval)        # never destroy: it may hold a draft
        return
```

Proved by enumerating the live process's top-level windows. 15 behavioural cases
pass against the extracted function with a stub self; **gate verified by
reintroducing the defect.**

Second half of the same commit: a window must not persist a maximized geometry
as a position preference, or one maximize silently undoes a parked-window fix.

---

## GATE-17 — A working dictation target with no control in the room

The note box IS registered via `bind("<FocusIn>", … _set_mic_target)`. There is
no 🎤 in the window, so the only route is a floating toolbar the panel covers.
Affordance defect, not a wiring defect. *(Not fixed.)*

---

## GATE-18 — The time log does not measure time; it counts check-ins ⚠ HIGH

`_log_time(category, minutes, note)` writes whatever it is handed, and every
caller hands it **the current interval preference**. No clock is read. The weekly
figure is `SUM(minutes)`, so every total and percentage is
`check-in count × interval setting`.

A 5h 2m gap between two consecutive rows was recorded as 35 minutes (20 + 15 —
the two spinner values in force). An 18-hour gap elsewhere in the data is
recorded as nothing at all. `created_at` holds the information needed and is
never consulted.

```
WRONG   minutes ← interval_setting
RIGHT   minutes ← now − created_at(previous row)
        if minutes > k × interval: ask, don't assume
```

**This is GATE-14 in a second feature** (the wheel trend graph plots save-count,
not time). Two features counting events and labelling the result "time":

> **LAW — a duration must be measured, never assumed.** Any column, axis or
> percentage labelled in units of time must derive from two timestamps. A count
> of events multiplied by an expected spacing is a count, and must be labelled
> as one.

Related: the prompt asks "what did you work on for the last ~N min?" using the
interval, not the real gap, so it misstates its own window after any pause.

---

## GATE-19 — After-Action Review: six findings

1. **Midnight rollover.** `today_str` is captured once at window open and used
   for the "Today" prefix, the jump-to-today hook and the clear-today guard.
   A window open across midnight files to the previous day while the header
   still reads "Today". Material for any overnight user.
2. **The evening nudge cannot fire outside 20:00–23:59**, and it is evaluated
   **once**, at startup. An app launched outside that window never nudges at all.
   Two faults stacked: a shift assumption, and a one-shot check where a
   recurring one was needed.
3. **No Save control in the window.** The only path that confirms on screen and
   refreshes the list is reachable solely from the floating toolbar; every
   in-window path saves silently. An empty frame holds the space where the
   button was.
4. **The list keeps showing today as "(empty)"** after text is entered, because
   the list refresh only runs on open and on the non-silent save.
5. **Opens centred, large, no geometry memory** — same pattern already fixed
   once in this codebase.
6. **Comments assert features were removed that the code still wires up.**

---

## GATE-20 — Save-on-navigate manufactures rows and rewrites history ⚠ HIGH

`_review_save()` writes unconditionally — no emptiness guard — and the silent
save fires on close, on jump-to-today, and on **every click in the past-entries
list**.

Consequences, both confirmed against the live table:

- **Blank rows are created by the app**, not the user. Opening the room files an
  empty reflection for the current day. The majority of stored rows are these
  artifacts.
- **Browsing the archive rewrites the archive.** Six rows took a fresh
  `updated_at` during three minutes of navigation. Content survives (the same
  text is written back) but the edit trail is destroyed, and the docstring
  promise *"past reviews are history"* holds "never deleted" while quietly
  breaking "never changed".
- **Latent loss path:** the loader returns empty strings on *any* read
  exception; the next navigation then upserts those blanks over real content.

```
RIGHT
    on navigate / close:
        if not dirty(shown_day): return          # reading is not writing
        if loaded_failed: refuse and say so      # never blank over content
        if all fields empty and no row exists: return
```

Cleanup of existing blank rows must come **after** the guard, or they regenerate.
That cleanup is the owner's call; it is his data.

---

## GATE-21 — Lead/Lag: the LAG half cannot work, and the cause is an unused name

```python
for ph, v, wd in (("now", lcur, 5), ("goal", ltar, 5), ("unit", lun, 5)):
    e = tk.Entry(lar, textvariable=v, width=wd, ...)   # ph never referenced
```

The placeholder text was written, carried in the loop tuple, and never applied to
the widget. The user sees three identical unlabelled 5-character boxes.

**Every active lag measure in the live table has `target = 0`.** The progress
readout is guarded behind `if tar`, so the LAG half of a lead-vs-lag scoreboard
has rendered no progress for any row since the feature was first used. A
cosmetic omission in code; total in effect.

`_lag_delete()` is implemented, correct, and has **zero call sites** — no route
to remove a lag measure.

**Cleared as sound:** the lead-measure toggle (primary key on
`(measure_id, day)`, insert-or-replace to set, delete to unset — zero duplicate
pairs across all stored marks) and the streak walk (counts back from today,
stops at the first gap).

---

## CROSS-CUTTING LAW — earned four times in one sweep

> **A capability with its affordance removed is a defect, not a simplification.**

| Gate | Capability present | Affordance missing |
|---|---|---|
| 17 | note box is a registered dictation target | no mic control in the window |
| 19.3 | save-with-confirmation exists | no Save button; empty frame remains |
| 20.1 | the refusal message IS produced | routed to a surface the room covers |
| 21 | `_lag_delete()` implemented and correct | zero call sites |

Each site carries a comment of the form *"… widgets were taken out of the
project"*. A past cleanup removed **controls** without removing or re-homing the
**functions behind them**, leaving correct code the user cannot reach.

**Gate at batch close:** for every public action method on the app class, assert
at least one call site outside its own definition. Dead-but-correct code is this
fault's signature. **Verify the gate bites by orphaning a live method.**

---

## Build order when the batch opens

1. **GATE-20** — the only finding with a path to silent loss of the owner's
   own writing.
2. **GATE-18** — then every time figure means something.
3. **REQ-TC-01** (per-button note + total) — depends on 2; building it first
   would promote a wrong number to the most prominent place in the panel.
4. **GATE-19.1 / 19.2** — date-boundary and nudge scheduling.
5. **GATE-21 L1**, then **17 / 19.3 / 20.1 / 21 L2** as one affordance pass.
6. **Shared window-geometry helper** — the centred/no-memory pattern recurs in
   every room walked so far. Fix once, not six times.
