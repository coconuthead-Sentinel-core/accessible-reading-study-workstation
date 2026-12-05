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

## GATE-22 — The offline/private lane: one confirmation, two defects

### Confirmed sound — inference is genuinely local

A 3B-parameter model runs through a local daemon over loopback. No cloud API,
no key, no per-token cost, and graceful degradation when the daemon is absent
(availability probe returns false; the call returns `None` and callers carry on).
**The part of the privacy design that matters most was built correctly.**

### The measured input ceiling

```
num_ctx        2048 tokens   (prompt + reply share one window)
num_predict     512 tokens   reserved for the reply
prompt budget  1536 tokens
system prompt   445 chars / 66 words ≈ 111 tokens
USER BUDGET   ~1425 tokens  ≈ 1,096 words prose, ≈ 982 words number-heavy
```

No widget caps the input anywhere in the chain; the text box is unbounded. Any
smaller figure carried in a user's head is folklore, and costs usable capacity.

### V1 — No length guard, so the model silently reads a truncated prompt ⚠

`ask()` and `stream()` pass user text straight through with no measurement, no
warning and no refusal. The backend drops the overflow and answers anyway.

Past the budget the user gets a **confident reply about text the model never
saw** — no error, no truncation notice, nothing in the output to reveal it.

This is the silent-decline family in its worst form: not a refused action but a
*wrong answer presented as a correct one*, on exactly the material people send to
a private assistant — figures, balances, logs — where an error is costly and
hard to spot.

```
RIGHT
    budget ← num_ctx − num_predict − estimate_tokens(system)
    if estimate_tokens(prompt) > budget:
        refuse WITH THE NUMBERS: "that's ~N words; this model takes ~M"
    # never silently send an over-long prompt
```

Secondary: no live word/token counter on the input, so the ceiling is invisible
even to a user who knows it exists.

### V2 — The "offline" document feature writes into cloud-synced storage

The document-drafting feature resolves its output directory under the user's
cloud-sync root. Every file in that folder carries the sync provider's
reparse-point attribute: on-demand managed. None is a cloud-only placeholder
today, so all open offline *now* — but the OS may evict them to placeholders
when reclaiming disk, and this machine's system drive runs near-full.

Two distinct mismatches with a local-first design intent:

1. **Confidentiality** — output is uploaded to a third-party sync service. That
   is private cloud, not public and not a git host, so the exposure is far
   smaller than a public-repo mistake. It is still not "local only", and the
   user should choose it knowingly rather than inherit it.
2. **Availability** — a document evicted to a placeholder is not on disk when
   the connection is not. The feature's own offline promise is not guaranteed by
   where it writes.

```
RIGHT
    personal_dir  ← %LOCALAPPDATA%\<app>\Documents     never synced
    shareable_dir ← <cloud root>\…                     sync is fine
    route by kind, or ask once — and SAY which was used
```

> **DECIDED 2026-12-05 — owner.** Yes: personal documents (balances, sleep,
> anything the user calls private) write to `%LOCALAPPDATA%` and never sync.
> The cloud-sync folder is retained for material intended to be shared.
> This is a settled scope decision, not an open question. Implementation is
> batched, not done — existing files in the sync folder are not to be moved
> without the owner's say-so, since they are his data.

### Not a defect

Generation runs on a background thread (no UI freeze), the input is a registered
dictation target, and the empty-request path shows a real message rather than
failing quietly.

---

## GATE-23 — Streak tracker: the kernel is shame-free, the calendar is a wall of red

`_tracker_day_state()`:

```python
if d > today or d < created: return "none"
if d.isoformat() in dates:   return "green"
if d == today:               return "pending"
return "red"            # every unmarked day since creation, forever
```

No concept of a paused, retired or not-yet-started habit. Measured against the
live table: **1,872 of 1,954 calendar cells render red — 96%.**

This contradicts the module it sits on. `lyceum/streaks.py` is careful,
evidence-cited work: one miss is a lapse not a broken chain; self-compassion
after a lapse predicts faster recovery; the `first_miss` message is deliberately
written to avoid shame. The kernel is right and the presentation layer defeats
it — the encouraging banner renders on top of a near-solid field of failure.

For a motivation tool, the instrument reports ~96% failure regardless of
behaviour. Not cosmetic.

**`_habit_delete()` is atomic, correct, orphan-free — and has zero call sites.**
Habits can never be removed, so abandoned ones keep accruing red forever. The
two defects compound. *(Fifth instance of the affordance law.)*

**Latent:** the habit selector keys a dict on a 40-character truncation of the
habit text, so two habits sharing that prefix would collapse to one entry
pointing at the later habit. Tested against live data — 12 habits, 12 distinct
labels, none unreachable. Not biting; logged because dictated habit names
commonly share openings.

**Cleared as correct:** `_habit_streak()` (with a deliberate grace — an unmarked
today counts from yesterday, so an unfinished day never zeroes a live streak),
`_habit_best_streak()`, the pure kernel, and backfill-by-clicking a past day.

---

## GATE-24 — The whole personal database is continuously mirrored into cloud storage

```
LIVE    %LOCALAPPDATA%\<app>\study.db                1,245,184 b   10:29:21
CLOUD   <sync root>\...\backups\study.db             1,245,184 b   10:29:22
CLOUD   <sync root>\...\study.db                       524,288 b   (stale, Jul)
```

Byte-identical, **one second behind the live write** — a continuous mirror, not
an occasional export. That database holds personal health, reflection, schedule
and goal data: every category the owner classed as private.

**Scope correction to GATE-22 V2.** The storage decision was framed around the
document-drafting output folder — three files. It must cover the backup path, or
the split is cosmetic: documents kept local while the database holding the same
facts syncs anyway.

**State the trade-off honestly.** This mirror is also the only backup, and the
live database sits on a near-full system drive. Removing it without a
replacement trades an exposure for a data-loss risk. Any fix must supply a
local-or-encrypted backup in the same change.

**Owner decision still open (batched):** backup destination — local-only, or
encrypted-then-synced. Existing copies are the owner's data; they are not to be
moved or deleted without his say-so.

---

## GATE-25 — Lead/Lag, second pass

**M1 — a money dialog is reused for any measurement.** The "update reading"
prompt calls a currency widget with a hard-coded `$`, in a dialog whose own
example is a body weight. The add-row parses its numeric fields through a money
parser. A lag measure is any result — pounds, days, pages, defects — and the
feature has been narrowed to one data type by its input widget.

**M2 — leads can be retired, lags cannot, in the same window.** The lead editor
offers *"leave a box empty to retire that measure"*, implemented as a proper
soft delete. The lag half has no equivalent — yet `lag_measures` carries an
`active` column, rows already exist with `active=0`, and `_lag_delete()` sets it
correctly with zero call sites. Working code behind both halves; a control in
front of only one. **Sharpest statement of the affordance law on this board.**

**M3 — the floating toolbar is not registered for Lead/Lag or Streaks.** The
dock map lists study, session start, session end, library, planning, prompt
library, review, time check. Add/Save/Delete therefore do nothing in these two
rooms, and the bar cannot dock there. It was the one place a Delete control
could have come from, as it does in Review.

Review and Time Check were *also* missing from that map and were each found by
owner QA — the comments say so. **Third repetition: a new window ships without
being registered with the toolbar.** That is a checklist item, not three bugs.

**M4 (latent)** — the three-slot lead editor renders only the first three active
measures while the room renders all of them, so a fourth would be visible and
uneditable. The cap itself is correct doctrine (2–3 leads).

**Field confirmation of GATE-21 L1.** Shown the add-lag row, the owner asked
*"is that self-explanatory? is that where we put a new entry?"* — he could not
tell what the four boxes were for. The unused-placeholder defect, found
statically, reproducing against a real user. Static finding, empirical
confirmation.

---

## NOTE-01 — What belongs in a lead/lag scoreboard (not a defect)

Recorded because the owner asked whether QA defects should be entered as
lead/lag items. **They should not**, for one conceptual and one mechanical
reason:

1. 4DX separates result from activity. *Finding* and *fixing* defects are
   activities → lead. *How many remain open* is the result → lag. A list of
   individual defects is neither; it is a backlog, and the backlog is this
   document.
2. Lead ticks reset daily — `lead_measure_marks` is keyed `(measure_id, day)`.
   A defect list there would demand re-ticking every morning. The data model
   forbids it.

Proposed, deliberately few:

```
LAG    "QA — open gates"   now 11   goal 0   unit gates
LEAD   Walk one room and log what I find
LEAD   Close one gate from the batch
LEAD   30 minutes on QA
```


---

## SECOND CROSS-CUTTING LAW — silent declines, three instances

> **A silent decline is a defect. If the suppressed action was a notification or
> a correctness check, suppressing it defeats the feature.**

| Gate | What was suppressed | What the user saw |
|---|---|---|
| 16 | the recurring check-in, whenever its popup was already open | the timer "never went off" |
| 20.1 | the archive-law refusal message | "the delete button does nothing" |
| 22 V1 | prompt-too-long, before sending | a confident answer about text the model never read |

GATE-22 V1 is the severe form: the other two withheld an action, this one
withholds a *warning* and returns plausible output in its place.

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

Ranked by *cost of being wrong*, not by effort. Correctness of stored data
first, then truthfulness of what is displayed, then reach.

| # | Item | Why here |
|---|---|---|
| 1 | **GATE-20** (save-on-navigate) | the only finding with a path to silent loss of the user's own writing |
| 2 | **GATE-22 V1** (no length guard) | returns a confident wrong answer; the user cannot detect it from the output |
| 3 | **GATE-18** (measure, don't assume duration) | until this lands, every time figure in the app is a count in disguise |
| 4 | **GATE-22 V2** (storage split) | **DECIDED — owner, 2026-12-05: yes.** Personal → `%LOCALAPPDATA%`, never synced; cloud folder kept for shareable material. Cheap now, expensive to unwind once documents accumulate |
| 5 | **REQ-TC-01** (per-button note + total) | **blocked on 3** — building it first promotes a wrong number to the most prominent place in the UI |
| 6 | **GATE-19.1 / 19.2** (date boundary, nudge scheduling) | wrong-day writes and a nudge that cannot fire outside one time window |
| 7 | **GATE-21 L1** (unused placeholder) | two words; unblocks a feature that has never worked |
| 8 | **Affordance pass** — 17, 19.3, 20.1, 21 L2 | one sweep, one law, one gate |
| 9 | **Shared window-geometry helper** | the centred/no-memory pattern appears in every room walked. Fix once, not six times |

Items 1–3 are correctness. 4 is a decision. 5–9 are reach and polish.

### Gates required at batch close

1. Every public action method has at least one call site outside its own
   definition. *(affordance law)*
2. No value labelled in units of time derives from a count × an assumed
   spacing. *(duration law)*
3. No early return on a notification or validation path without a user-visible
   signal. *(silent-decline law)*

**Each gate must be verified by reintroducing its defect.** Four gates in an
earlier batch were green with their defect in place.
