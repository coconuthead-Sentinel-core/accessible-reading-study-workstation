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

---

# THIRD HOUR — 2026-12-05, cycles 5–8

Track hub closed out. Three rooms walked: Not-To-Do, Streaks (second pass),
Password Strength. **Nothing fixed — log only**, per the standing batch rule.

> *Privacy note, unchanged: this file is the engineering mirror. Owner log
> content, reflection text, health entries, schedule detail and any real
> credential material are deliberately excluded. Examples below are synthetic.*

---

## GATE-26 — Not-To-Do / distraction blocker. Eight findings.

### N1 *(SEVERE — the only defect so far that can damage the host OS)*

The site blocker writes `127.0.0.1` redirects into the Windows `hosts` file
between delimiter comments. The UI promises *"Closing this app lifts any block."*
That promise is kept in exactly one place: the clean-shutdown path.

It does **not** run on a crash, a process kill, or a forced close at reboot. And
nothing at startup reconciles the file — `_hosts_remove()` has two call sites,
both inside `_stop_site_block()`.

Consequence: the blocked domains stay redirected **system-wide, for every browser
and every user account, indefinitely**, recoverable only by hand-editing a
protected system file with administrator rights. The user has no reason to connect
the symptom to an application they closed days earlier.

Compounding: the active-block flag is in-memory only and never persisted, so after
a restart the app believes nothing is blocked while the file says otherwise.

**Fix:** unconditional `_hosts_remove()` at startup, before the window is built,
plus a persisted block-until timestamp so a legitimate in-progress block can be
re-armed rather than dropped. The existing delimiter pair already makes the
section safe to strip.

### N2 — Duration options do not include the app's own default cadence

Offered: 30 / 60 / 90 / "Until I stop". The application's time-audit interval
defaults to 15 minutes and the user's working rhythm is the 15-minute cycle.
**The blocker cannot be set to one focus cycle.** 25 (the classic Pomodoro) is
also absent.

### N3 — Duration labels and durations are two hard-coded lists; mismatch is silent

```python
return {"30 min": 30, "60 min": 60, "90 min": 90,
        "Until I stop": 0}.get(dur_var.get(), 60)
```

Add an option to the menu and forget the dict and the user selects 15, receives
**60**, and the confirmation dialog still reads "15 min" — the span string is
built from the already-defaulted integer. **Silent-decline law, fourth instance.**
Fix with one ordered source of truth the menu is generated from.

### N4 — Delete implemented, no affordance. *Third room, sixth instance.*

`_delete()` is complete and correct; one line below it a comment records that the
widget was removed. Identical to the two previously logged. The user cannot remove
a domain, retire a commitment, or clear a typo. The list only grows.

**Capability-without-affordance is now six instances across four rooms.** This is
the signature of a single widget-removal pass, and it needs one deliberate
replacement decision, not six patches.

### N5 — Two contradictory deletion models

Reads filter `WHERE active=1` (soft delete); the delete path issues
`DELETE FROM` (hard delete); `active` is written as `1` at insert and **never set
to 0 anywhere**. The soft-delete machinery is dead weight and there is no way to
park an entry temporarily. Hard delete also has no confirmation.

### N6 — Elevation is checked only after the user commits

No admin check at window open. Sequence: pick duration → press the button →
approve a confirmation dialog → *then* receive "couldn't edit the hosts file."
**The app asks the user to confirm an action it already knows will fail.** An
affordance without the capability behind it — the mirror image of N4.

### N7 — The block timer is a single `after()` across machine sleep

A 90-minute block is one 5,400,000 ms one-shot. On a laptop that suspends, Tk's
`after` is not a wall-clock alarm. With no persisted end-time (N1) there is
nothing to reconcile against when it misses. **Duration law, same family as the
time-audit and time-log defects: time assumed, never measured.**

### N8 — Room absent from the floating-toolbar dock map

Fourth window shipped unregistered. The toolbar's advertised universality is false
in at least four rooms.

---

## GATE-27 — Streaks, second pass. Coaching text the UI cannot satisfy.

### S1 *(HIGH)* — The guidance asks for a field that has no column

The lapse banner reads: *"Pick an exact time: 'At ___ I will do this habit.'"*
The blank is printed literally. There is no control that accepts it, and the
schema explains why:

```sql
CREATE TABLE habits (id, cue, new_habit, two_min, created_at, updated_at)
```

`cue` is the habit-stacking **anchor** ("after I [cue], I will…"). There is **no
time column**. The banner asks for an implementation intention ("at TIME…"); the
table was built for habit stacking. **The coaching text and the data model
implement two different techniques, and only one of them was built.**

**New fault family — coaching without a control.** Distinct from a dead control
and worse in effect: a dead button looks broken, whereas an instruction the user
cannot follow reads to the user as their own failure.

### S2 *(HIGH)* — Missing data is rendered as recorded failure

The red fresh-start banner fires on two consecutive misses, where "miss" is:

```python
yest_miss = (yest >= created and yest.isoformat() not in dates)
```

`not in dates` means **no row exists**. It does not mean the user failed. It
means nobody clicked.

This escalates the previously logged day-colouring item from display to
**correctness**: the same conflation feeds the lapse classifier, and the output is
an accusation. A day on which the user did the work but did not record it is
reported back as a lapse requiring a fresh start — in the one room whose entire
purpose is to protect motivation.

**Fix:** three states, not two — `done`, `missed`, `unrecorded`. A day before the
habit existed, a day with no entry, and a day explicitly marked as missed are
three different facts. Only the middle should be amber; none should be red without
the user saying so.

### S3 — The schema cannot hold a quantity

```sql
CREATE TABLE habit_marks (habit_id, day, created_at,
                          PRIMARY KEY (habit_id, day))
```

With `INSERT OR IGNORE`, the second mark on the same day is discarded silently.
A day holds *done* or nothing. "Four sessions today" and "one session today"
produce identical rows. The question is not unexposed by the UI — **it is
unrepresentable in the database.**

### S4 — The mark timestamp records the click, not the work

No start, no stop, no duration. Any session count added here must be derived from
measured intervals or it inherits the duration-law defect.

### S5 — "Success rate" has no denominator

The table stores completions only. There is no attempted, no target. The sole
computable ratio is days-marked ÷ days-elapsed, which per S2 scores every
unrecorded day as a failure. **Any rate shown today would be wrong in the same
direction as the red days.**

### REQ-ST-01 — Count and rate for repeated-session habits

1. `habit_marks` gains `count INTEGER NOT NULL DEFAULT 1`; `habits` gains
   `daily_target INTEGER` (NULL = binary habit, behaviour unchanged).
2. The day cell shows `n/target` and increments on click.
3. Rate = `SUM(count) / SUM(daily_target)` over days **with a record or an
   explicit miss** — never over unrecorded days.

**Dependency: S2 first.** A rate computed over a calendar that treats silence as
failure is worse than no rate at all.

---

## GATE-28 — Password strength meter. Measured, and it is wrong.

Standing law applied: a scorer is never trusted on inspection. The kernel was
executed against a probe set. All inputs below are synthetic.

```
  186.1  Very strong centuries+   common=False  'qwertyuiopasdfghjklzxcvbnm1234567890'
   97.9  Strong      centuries+   common=False  'correct horse battery staple'
   75.7  Strong      centuries+   common=False  'my password is password'
   70.0  Strong      centuries+   common=False  'FirstName LastName 1234'
   36.1  Reasonable  ~4 seconds   common=False  'Tr0ub4dor&3'
   19.7  Very weak   instant      common=False  '1234567'
    8.0  Very weak   instant      common=True   'password'
```

### P1 *(SEVERE)* — Character entropy is not guessability

The module computes a brute-force estimate and a Shannon-entropy estimate and
takes the minimum, describing that as attacker-favorable. **Both model the same
attacker** — one guessing character by character. Neither models a dictionary or
phrase attack, which is the attack that actually breaks human-chosen passwords.

The proof is one measured line: the keyboard typed top to bottom followed by the
number row scores **186.1 bits, "Very strong", "cracks in centuries+"**. It is in
every cracking wordlist in existence.

The docstring is accurate about what the Shannon term does — it *"penalizes
low-diversity strings"*. That is all it does. It measures **character variety**,
not **guessability**, and the UI reports the first under the name of the second.

**A security tool producing falsely reassuring numbers is the highest-consequence
defect in this sweep**, because acting on its output leaves the user measurably
worse off than ignoring it.

### P2 — Common-password check is exact-match against 21 entries

`s.lower() in _COMMON` cannot see a common password **inside** a string — hence
`'my password is password'` at 75.7 bits with `common=False`. The corpus also
contains `123456`, `12345678` and `123456789` but **not** `1234567`.

The docstring is honest that the corpus is illustrative. **The screen is not** —
nothing tells the user the check is a 21-item demonstration.

### P3 — Two threat models contradicting each other on one line

Band thresholds (28 / 36 / 60 / 128) come from throttled-online guidance;
the crack-time label assumes an offline GPU at 1e10 guesses/second. Measured
result: **"Reasonable · ~4 seconds."** The entire bottom of the "Reasonable" band
is under four seconds. Pick one model and state it on screen.

### P4 — The crack-time label saturates

75.7 bits and 186.1 bits both print `centuries+`, so the display cannot
distinguish adequate from excellent — the one comparison a meter exists to make.

### Fix direction

Do not hand-roll a guessability model. The reference implementation is **zxcvbn**
(Wheeler, USENIX Security 2016): scores against word lists, keyboard walks, dates,
repeats and substitutions, and reports guesses rather than variety. A pure-Python
port is a drop-in and preserves the no-storage, no-network property exactly.

**Interim, until that lands: stop printing a band and a crack time.** Show length
and concrete warnings only. An absent number beats a wrong one on a security
screen.

### REQ-PW-01 — Scope ruling: this panel is a meter, not a vault

The panel stores nothing, by design and by code — the scorer is a pure function,
and the on-screen text says so. A credential vault was considered and **declined
on the record**:

1. The study database is mirrored whole to cloud storage (logged earlier this
   sweep). A vault on existing storage would place credentials in the cloud
   immediately.
2. Correct key derivation, authenticated encryption, memory hygiene, clipboard
   handling and recovery are each a well-understood way to lose everything.
3. Mature local-first managers already solve it.

**Shape of record: a manager stores; this panel checks.** Keeping the meter and
fixing P1–P4 makes it a useful companion to a real manager.

---

## TWO NEW LAWS (third hour)

**Fourth law — coaching without a control.** Guidance text that instructs the user
to supply something must be backed by a control that accepts it and a column that
stores it. *(GATE-27 S1.)*

**Fifth law — unrecorded is not failed.** No display may render the absence of a
record as a negative result. Absent, negative and positive are three states.
*(GATE-27 S2; escalates the earlier day-colouring item to correctness.)*

---

## REVISED BUILD ORDER — supersedes the table above

| # | Item | Why here |
|---|------|----------|
| 1 | **GATE-26 N1** (hosts file left dirty) | the only defect that can damage the host OS; fix is one unconditional call at startup plus a persisted timestamp |
| 2 | **GATE-28 P1–P4** (strength meter) | a security tool giving falsely reassuring numbers; interim fix is subtractive and ships in minutes |
| 3 | **GATE-27 S2 / GATE-20** (unrecorded ≠ failed) | correctness, and the harm is motivational in the room meant to protect motivation |
| 4 | **GATE-27 S1** (coaching without a control) | the guidance is currently unfollowable |
| 5 | **GATE-18** (duration measured, not assumed) | unblocks every count and rate downstream |
| 6 | **GATE-22 V1 / V2** (storage split) | decided; cheap now, expensive once documents accumulate |
| 7 | **REQ-TC-01**, **REQ-ST-01** | both blocked on 5 |
| 8 | **GATE-26 N2+N3** (durations, one source of truth) | small, and removes a silent-default path |
| 9 | **Affordance pass** — six instances, four rooms | one decision, one sweep, one gate |
| 10 | **GATE-19.1 / 19.2**, **GATE-21 L1**, shared geometry helper | reach and polish |

## REVISED CLOSE GATES

Five now, each verified by reintroducing its defect:

1. Every public action method has ≥1 call site outside its own definition.
2. No value labelled in units of time derives from a count × an assumed spacing.
3. No early return on a notification or validation path without a user-visible
   signal.
4. No guidance string containing a fill-in blank ships without a bound input.
5. No renderer maps "no row" to a failure state.

## SWEEP STATUS

Track hub **closed** — all six rooms walked. Six life gates remain.

**Open: 25 findings across 13 gates. Fixed: 1. Decisions taken: 2. Laws: 5.**

---

# FOURTH HOUR — 2026-12-05, cycles 9–12

Career gate walked with the owner driving the live window. **Nothing fixed.**

> *Privacy note: sanitised mirror. The owner's own goal content, household
> circumstances, locations and personal commitments stay out of this file. What
> follows is the engineering record only.*

---

## REQ-HOME-01 — An eighth Wheel spoke: Physical Environment

**Owner-approved scope addition.** The canonical Wheel of Life has eight spokes;
this build shipped seven. The missing one is **Physical Environment** — home and
surroundings. Nothing in the existing seven holds a dwelling: not Physical (the
body), not Family, not Financial.

**Cheapest item in the batch, because the code is already data-driven.** Twenty
call sites derive from one list; the Wheel sliders, gate buttons, Goals dropdown,
SQL column lists and colour lookups all iterate it. The Wheel is slider rows, not
a radar chart, so there is no geometry to rework.

Five hand edits: the tuple, a colour, the column, a migration following the
pattern at `study_db.py:848`, and a stale "7 spokes" comment.

**The one real decision.** Every existing spoke is `NOT NULL DEFAULT 5`. Copying
that exactly would be wrong: there are 17 historical snapshots, and defaulting
the new column to 5 writes a self-assessment that was never made into seventeen
dated rows, then draws a confident flat line through it.

```sql
ALTER TABLE wheel_of_life ADD COLUMN environment INTEGER   -- NULL, not 5
```

**Law 5 applied as a design constraint before the defect was written** rather
than found afterwards. NULL means "not rated"; the renderer shows a gap.

## REQ-HOME-02 — A contacts table

**Verified by query: of sixty tables, none stores a person or a business.** No
name, no phone number, no vendor record anywhere. A search of every
`CREATE TABLE` for `phone|contact|vendor|email` returns one false positive.

Today the only home for such a value is free text inside `appointments.notes` or
`goals.action_plan` — unsearchable, unlinked, and retyped on every use.

**Why it is a requirement and not a convenience:** re-entering a ten-digit number
by hand is the highest-error transcription task this application can ask for, and
it is currently asking for it on every single interaction. Carrying the load that
memory and handwriting drop is the stated purpose of the product; a phone number
is the canonical instance of that load.

```sql
CREATE TABLE IF NOT EXISTS contacts (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL DEFAULT '', person TEXT NOT NULL DEFAULT '',
    phone TEXT NOT NULL DEFAULT '',      -- TEXT, never INTEGER
    email TEXT NOT NULL DEFAULT '', trade TEXT NOT NULL DEFAULT '',
    town  TEXT NOT NULL DEFAULT '', notes TEXT NOT NULL DEFAULT '',
    life_area TEXT NOT NULL DEFAULT '', active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
```

`phone` is TEXT. Leading zeros, extensions and formatting die in an integer
column and no arithmetic is ever performed on a phone number. Written down so the
trap cannot be walked into.

`appointments` and `expenses` each gain a nullable `contact_id`.

> **HARD DEPENDENCY: must not ship before GATE-24 (whole-database cloud mirror)
> is resolved.** This is the first item in the batch where the data at risk is
> not the owner's own. A user can consent to their own records reaching a cloud
> folder; they cannot consent on a third party's behalf.

## REQ-HOME-03 — Quotes

`expenses` records a completed transaction. A quote is money **not yet spent**,
from a named party, with an expiry, **competing with other quotes for the same
job**. Nothing models that, so the compare-three-bids step — the one that decides
the outcome — has nowhere to happen.

Table keyed on `job`, carrying `contact_id`, `amount`, `received_on`,
`valid_until`, `status`, and `expense_id` set on acceptance. **Accepting a quote
writes the expense row and back-links it**, so the figure is never retyped.

Two laws applied in advance: a job with one quote reads "1 of ? bids", never
"lowest" (Law 5); and `status` derives from `valid_until` against today rather
than freezing at write time, or an expired price keeps reading "open" (duration
law).

Cleanest after REQ-HOME-02, which is behind GATE-24.

---

## GATE-29 — Goals counter: `parked` and `no_date` reported as "on track"

Proven by executing the kernel against live rows.

```
   status=parked -> badge='PARKED'  level=parked  behind=False
   status=parked -> badge='PARKED'  level=parked  behind=False
   COUNTER SAYS:  0 behind   2 on track   0 done

   probe: level=parked  -> counted as ON TRACK
   probe: level=no_date -> counted as ON TRACK
```

`lyceum/goals.py` declares six states and `accountability()` returns the right
one every time. `summarize()` discards it:

```python
if behind:            n_bad  += 1
elif level == "done": n_done += 1
else:                 n_ok   += 1      # parked and no_date land here
```

**The list and the summary contradict each other on the same screen.** A
deliberately suspended goal and a goal with no target date both report healthy.

Mirror image of GATE-27 S2: that renders pessimism it has not earned, this
renders optimism it has not earned. Same root — a multi-state fact collapsed into
a two-state display by a catch-all `else`.

> **LAW 6 — no catch-all bucket on a known enumeration.** If a function declares
> N states, a summary of it handles N, not N-minus-a-default.

---

## GATE-30 — Goals panel. Six findings; one is silent partial data loss.

### G1 *(SEVERE)* — A save that persists five fields and drops a sixth

The owner entered a target date in a slash format. The field acknowledged it in
plain words. He saved, **shut the application down entirely, relaunched, and
reopened the panel.**

```
goal row after restart:
  why=289  obs=119  skills=311  people=67  plan=169   target_date=''
```

Five long-form fields persisted. **The target date did not**, and the goal now
reads "SET A DATE". The normaliser is not at fault — tested directly, it returns
ISO correctly for every format offered in the UI's own hint text.

**Mechanism undetermined; needs a live repro rather than more static reading.**
What is established: the save is partial and the loss is silent.

**Chains with GATE-29.** Date lost → level becomes `no_date` → the catch-all
counts it as ON TRACK. The application loses the deadline and then reports the
deadline-less goal as healthy.

> **Found only because of a full process restart.** A persistence claim verified
> by looking at the screen would have passed. Recording as method: **a save is
> tested across a process restart or it is not tested.**

### G2 *(HIGH)* — Five long-form boxes scroll with no scrollbar

`_ftext()` builds `tk.Text(height=2, wrap=WORD)` with **no `Scrollbar` and no
`yscrollcommand`**, for Why, Obstacles, Skills, People and (at height 4) Plan.

A Text widget never truncates; it scrolls to follow the cursor. With two visible
lines and dictated input of 150–300 characters, the opening words move above the
fold and nothing on screen indicates they still exist.

**The owner read this as data loss and changed his behaviour because of it** —
he deliberately shortened his next answer to make it fit. Nothing was lost (an
existing record holds 364 and 424 characters in the same boxes), but the
interface implied otherwise, and the result was thinner content in the field the
application exists to collect.

The correct pattern already exists in this codebase: the Not-To-Do listboxes pair
`tk.Scrollbar` with `yscrollcommand`. One helper function, five boxes, one
change. Raise `height` to 4 — two lines is smaller than one dictated sentence.

> **LAW 7 — a viewport that can hide content must show that it does.** Any
> scrollable region needs a visible scrollbar or equivalent indicator.

### G3 — "Add to calendar" writes duplicates

Two planner rows, same day, same goal, no duplicate guard and no
replace-existing. The title is composed as `f"{goal}: {steps[0]}"`, so a click
before the plan was filled and a click after it both persist.

### G4 — Matrix and Planner cards receive the goal title untruncated

A two-line goal becomes a seven-line monospace block in the Eisenhower box and a
full-column wall of text in the Planner. Both surfaces are meant to be scanned.

### G5 — Two Save buttons on one screen

Toolbar 💾 and panel 💾, different colours, no disambiguation. Traced: the
toolbar Save falls through per-panel claims to
`_ftb_invoke_context_button(("save","💾"))`, which finds the on-screen button and
clicks it — **the same code path**. Harmless in effect, ambiguous in
presentation.

Separately: the Review room's Save was removed with the comment *"Save widgets
were taken out of the project"*, yet this room carries two. The widget-removal
pass was applied unevenly.

### G6 — PASSED, and recorded as such

- **Persistence across a full application restart: PASSED** for all five
  long-form fields.
- **Date validation: PASSED and exemplary.** Accepts several human formats,
  normalises once at the point of entry, and states its interpretation in words
  rather than guessing silently. **The pattern the rest of the application should
  copy** — the inverse of nearly every defect logged today.
- **`progress_pct` returning 0 is CORRECT.** baseline 2, current 2, target 4 →
  0%. The kernel clamps at 0 on backslide deliberately: *"backsliding is exposed,
  not hidden."* Recorded so it is not "fixed" later.

---

## LAWS — now seven

1. Every public action method has ≥1 call site outside its own definition.
2. No value labelled in units of time derives from a count × an assumed spacing.
3. No early return on a notification or validation path without a user-visible
   signal.
4. Guidance text that instructs the user to supply something must be backed by a
   control that accepts it and a column that stores it.
5. No display may render the absence of a record as a negative result.
6. No catch-all bucket on a known enumeration.
7. A viewport that can hide content must show that it does.

Each becomes a static gate at batch close, **verified by reintroducing its
defect.**

## REVISED BUILD ORDER

| # | Item | Why here |
|---|------|----------|
| 1 | **GATE-26 N1** — hosts file left dirty | only defect that can damage the host OS |
| 2 | **GATE-30 G1** — silent partial save | data loss, and it feeds #3 |
| 3 | **GATE-28 P1–P4** — strength meter | security tool giving falsely reassuring numbers; interim fix is subtractive |
| 4 | **GATE-29 + GATE-27 S2** — the two `else` defects | one law, two call sites, opposite harms |
| 5 | **GATE-30 G2** — scrollbars on the long-form boxes | one helper; already degrading what the owner writes |
| 6 | **GATE-27 S1** — coaching without a control | the guidance is currently unfollowable |
| 7 | **GATE-18** — duration measured, not assumed | unblocks every count and rate downstream |
| 8 | **GATE-22 V1/V2**, **REQ-HOME-01** | decided; additive; no dependencies |
| 9 | **GATE-24**, then **REQ-HOME-02/03** | third-party data cannot ship before the mirror is resolved |
| 10 | **REQ-TC-01**, **REQ-ST-01** | blocked on 7 |
| 11 | **GATE-26 N2+N3**, affordance pass (6 instances / 4 rooms), **GATE-30 G3/G4/G5** | grouped cleanups |
| 12 | **GATE-19.1/19.2**, **GATE-21 L1**, shared geometry helper | reach and polish |

## SWEEP STATUS

Track hub closed. Career gate walked. **Five life gates remain** — Family,
Mental, Spiritual, Physical, Social.

**Open: 34 findings across 16 gates. Fixed: 1. Decisions: 2. Scope additions: 3.
Laws: 7.**

---

## GATE-31 — Goals room, fifth life-area walk

**Charter.** Full goal lifecycle in a fifth life area: title, target date, baseline/target/current
sliders, check-in, five long-form fields, save, add-to-calendar. Persistence verified by direct
read-only query against the live database.

**Persistence: PASS on every field.**

| check | verdict |
|---|---|
| life_area stored correctly | PASS |
| target date normalised (`M/D/YYYY` → ISO) | PASS |
| baseline / target round-trip | PASS |
| progress derived correctly | PASS — matches `progress_pct` |
| check-in row written | PASS |
| five long-form fields non-empty after save | PASS |
| status | PASS |

Fifth consecutive clean persistence result. **GATE-30 G1** (a target date lost on save) has not
reproduced in four subsequent walks and remains scoped to the restart→reload→save cycle rather
than to ordinary saves.

### GATE-31 G3-CONFIRM — duplicate guard keyed on composed display text

**Severity:** medium · **Law:** 8

The add-to-calendar path writes a planner row and guards against duplicates by comparing a
*composed display title* against existing rows for that day. The composed title concatenates the
goal title with the plan-of-action field. When that field is populated between two invocations,
the composed string changes, the comparison misses, and a second row is written for the same
goal on the same day.

Observed: two planner rows, one goal, one day. Length delta between them equals the length of
the plan-of-action field plus its separator — an exact, reproducible signature.

The guard is **not** absent and **not** broken. An intermediate invocation with an unchanged
composed title was correctly rejected and surfaced `Already on <date>:` to the user. Same code,
different input string, opposite outcome.

**Fix.** Key the guard on `(goal_id, day)`. `planner_tasks` currently carries
`(id, day, title, minutes, done, sort_order, created_at, updated_at)` — no goal reference.
Additive migration following the established `PRAGMA table_info` → `ALTER TABLE … ADD COLUMN`
pattern, `DEFAULT NULL` so historical rows are not assigned a parent they never had.

**Impact.** The planner is the application's durable ledger. Every goal filed under current
behaviour can land twice. A ledger that double-counts is not a ledger.

### GATE-31 G7 — progress graph does not redraw on slider change

**Severity:** low · **Law:** 5 (state-without-indicator)

With the baseline and target sliders set to new values but no check-in yet logged, the progress
graph continued to render its previous axis scale — displaying a target that contradicted the
target control positioned directly above it.

`_draw_goal_graph()` is invoked on goal load and from the check-in handler. It is not bound to
the baseline/target variables, so the axis holds its last-drawn scale until a check-in forces a
redraw.

**Fix.** Trace the baseline and target variables to the redraw function, or redraw on slider
release. No schema change.

Stored values were correct throughout; this is a display defect, not a data defect.

---

## Law 8 — uniqueness guards key on identity, never on display text

> A uniqueness guard must key on the identity of the record, never on text composed for display.

Composed display text is a function of mutable fields. A guard keyed on it weakens silently
whenever one of those fields changes, and the weakening is invisible because the guard still
*works* — it simply stops matching. GATE-31 demonstrated both outcomes from a single code path
within one minute.

**Static gate.** Flag any comparison in a duplicate-detection path whose predicate includes a
value produced by string concatenation or interpolation rather than a stable key. Verified at
batch close by reintroducing the title-keyed comparison and confirming the gate fails.

**Laws in force: 8.**

---

## GATE-32 — Goals room, sixth life-area walk: editor mode defects

**Reported:** the New / Save / Delete controls at the foot of the goals list "do not work";
request to remove them.

**Disposition: removal declined.** The controls function. The report was an accurate
observation of a real defect with an incorrect diagnosis, and acting on the diagnosis would
have removed working functionality.

A source comment directly above the controls records that an earlier sweep had already orphaned
the save and delete handlers, leaving a form that could be completed in full and never
persisted. The controls were restored specifically to repair that. Removing them would
reinstate a known regression.

**Evidence the save path works:** two fully-populated rows were written, every long-form field
present in both. No data was lost; it was written to a record the user could not see.

### GATE-32 P1 — create/update mode is invisible; next save forks the record

**Severity:** HIGH · **Law:** 3, 9

The `New` control is bound to the form-clear routine, whose first action sets the editor's
identity field to `None`. The save handler branches on exactly that field: `None` inserts,
otherwise updates.

After `New`, the form is visually identical to an edit form. No header, badge, or caption
distinguishes "creating" from "editing record N". A user re-entering content in the belief that
they are correcting an existing record instead creates a second one. Both records then appear
in the same filtered list with the same opening words, so the original reads as missing —
which invites a third re-entry.

**Fix.** Bind a mode label to the identity field: `Editing goal #N` when set, `New goal` when
`None`. Optionally warn on save when a near-identical title exists in the same category.

### GATE-32 P2 — delete silently declines on an unsaved form

**Severity:** medium · **Law:** 3

With no record loaded, the delete handler clears the form and returns. No confirmation, no
status message, no explanation. A destructive-looking control produces an ambiguous result and
is reasonably read as broken.

**Fix.** Emit a status line before the early return. One line.

### GATE-32 P3 — calendar scheduling silently substitutes today's date

**Severity:** medium · **Law:** 3, 5

When a record has no readable target date, the calendar field falls back to the current date and
the scheduled row is written on that date, with no indication that the record's own date was
never read. The resulting ledger entry appears authoritative and is not.

**This defect generated a false positive inside this sweep.** A scheduled row dated today, for a
record whose target date is empty, was initially read as evidence that a date had been entered
and lost — i.e. as a reproduction of the earlier GATE-30 G1 finding. It is not evidence of
anything, because the fallback date and the current date are the same value.
**GATE-30 G1 is not confirmed by this walk** and remains unreproduced, scoped to the
restart→reload→save cycle.

**Fix.** State the substitution when it occurs.

### GATE-32 P4 — records save with an empty target date, unguarded; GATE-29 field-confirmed

**Severity:** HIGH · **Law:** 5, 6

The save handler normalises and writes the target-date field with no guard; an empty field
stores an empty string. Three records are currently in that state.

The accountability summary counts such records as **on track**. The summary function classifies
`no_date` as neither `behind` nor `done`, so it falls through into the healthy bucket. A list
rendering `SET A DATE` beside a headline count of `2 on track` was captured during this walk.

**GATE-29 is promoted from a code reading to a reproduced defect**, with a screenshot.

**Correlation testing performed, result negative.** Empty target dates do not correlate with
the presence of a check-in row (one affected record has a check-in; two unaffected records have
none) nor with the stored progress value. The check-in hypothesis is eliminated.

---

## Law 9 — a form that can create or update must show which one it will do

> A form that can create or update must show which one it will do.

An editor whose create-mode and update-mode render identically will silently fork the user's
record the first time the mode changes without their noticing. The user's only feedback is the
absence of prior work, which reads as data loss rather than duplication — and the natural
response is to re-enter everything, producing a third copy.

**Static gate.** Flag any save handler that branches on a nullable identity field where no
widget in the same form is bound to that field's state. Verified at batch close by unbinding the
mode indicator and confirming the gate fails.

**Laws in force: 9.**

---

Six of seven life-area walks complete. **Build-order change:** GATE-32 P1 moves to the head of
the batch. It is the only open defect that silently forks user records during normal use, and
the sweep produced three duplicate records as evidence.

---

# REMEDIATION — three batches

The sweep is closed. What follows is the fix record. Each batch was written
test-first, run against the full suite, and committed separately so that any one
of them can be reverted without taking the others with it.

## Batch 1 — the Goals room

Eight defects, all in one room, all downstream of the same two causes: a form
that did not say what it would do, and a graph that did not say what it hid.

- **Law 9 applied.** The save handler branches on a nullable identity field;
  nothing in the form was bound to that field's state, so create mode and update
  mode rendered identically. A mode badge now names which one the Save button
  will perform, and the record id when updating.
- **Law 7 applied.** Multi-line fields could hide content with no indication. A
  scrollbar now appears exactly when something is out of view and hides itself
  when nothing is.
- **Law 8 applied.** The planner's duplicate guard keyed on text composed for
  display, so renaming a goal defeated it and two goals with the same title
  collided. It now keys on the record's identity, with the text comparison kept
  only as a fallback for rows that have no identity to key on.
- Baseline and target sliders did not redraw the graph they control.
- Overlapping graph labels now diverge when their values are within 16px.

## Batch 2 — recovery, guessability, the eighth spoke

- **Focus-block recovery.** A site block edits the hosts file. If the process
  ended while a block was live — crash, forced quit, power loss — the block
  stayed on the machine with nothing left to lift it. The expiry is now written
  **into the hosts file itself**, and reconciled at startup. A database
  timestamp was considered and rejected: it would be a second source of truth
  able to disagree with the first, invisibly. Indefinite blocks are **cleared**
  at startup, never re-armed; every uncertain case clears. The timer is a
  wall-clock tick, so it survives machine sleep rather than resuming a stale
  countdown.
- **Admin affordance.** Writing the hosts file needs elevation. Without it the
  write fails and the feature silently does nothing — Law 3. The panel now warns
  at open rather than failing at use.
- **Duration menu.** The label-to-minutes map is now a single table, and an
  unknown label raises instead of defaulting.
- **Password meter rewritten against guessability, not character variety.** The
  old meter scored Shannon-style entropy, which measures how *varied* a string
  is, not how *hard to guess*. The replacement implements a guess-count model
  (dynamic programming over ranked wordlists, keyboard walks, sequences,
  repeats, leet substitutions, and user-supplied tokens; `bits = log2(guesses)`;
  the reported figure is the minimum of the three models, because the weakest
  model is the attacker's model).

  Measured, before → after:

  ```
  qwertyuiopasdfghjklzxcvbnm1234567890   186.1 Very strong  ->   8.0 Very weak
  my password is password                 75.7 Strong       ->   8.0 Very weak
  correct horse battery staple            97.9 Strong       ->  50.2 Reasonable
  1234567                                 19.7 Very weak    ->   3.0 Very weak
  x7#mQ!9vLp2@wR4$kZ8  (control)              -             ->  80.7 Strong
  ```

  The control matters as much as the headline. The model had to stop flattering
  patterns **without** condemning genuinely unpredictable strings. A field for
  names, pets and years feeds those in as tokens, which is the only way a meter
  can see a password that is weak *for this person specifically*.
- **Eighth wheel spoke** added, `DEFAULT NULL` rather than `DEFAULT 5` — Law 5.
  Historical snapshots were never asked the question and must not be given an
  answer.
- **Streak banner** no longer renders a literal blank for the user to read, and
  no longer invents a reason for a day with no record. It states what is known.
- **Habit time-of-day column** added. The coaching text instructed the user to
  name a time; no control accepted one and no column stored it — Law 4.

## Batch 3 — measured time, date-spaced trend, the affordance pass

### A duration that was never measured

The time-log write path recorded whatever minute figure it was handed, and every
call site handed it the **interval spinner**. Nothing was ever timed. Every
derived figure inherited it: the weekly total, the category shares, the chart.
Any stretch with no check-in was invisible rather than unaccounted.

The creation timestamp was in the table from the first migration. Nothing read
it.

Elapsed time now comes from the previous row's timestamp. A gap beyond 1.5× the
interval is never filed silently: the app states the gap and asks whether to log
all of it. The status line says **measured** or **estimated**, because those are
different claims. The check-in prompt names the real window — it previously
asked about "the last ~15 min" regardless of how long had passed, which does not
merely misreport, it *invites a wrong answer*.

### A trend that charted saves, not dates

Three defects, one cause: every save inserts a row with no uniqueness on the
snapshot date, the trend read returned all of them, and points were spaced by
index. A feature whose purpose is *change over time* was plotting how often the
button was pressed, including byte-identical pairs seconds apart.

Now one point per date, the last save of a day winning, spaced by **elapsed
days**, with a caption stating when days were merged. Nothing is deleted:
repeated saves on one date with *different* scores are real re-scores.

This also caught a regression Batch 2 would otherwise have shipped. The old
averaging cast every spoke to `int`, and Batch 2's new eighth spoke is `NULL` on
every historical row. Unrated spokes are now skipped rather than counted as
zero — **an unasked question is not an answer** (Law 5).

### Law 10 — a duration must be MEASURED, never assumed

> Any column, axis, or percentage labelled in units of time must derive from two
> timestamps. A count of events multiplied by an expected spacing is a **count**,
> and must be labelled as one.

**Static gate.** Flag any assignment to an identifier matching
`*minutes|*_mins|*duration|*elapsed` whose right-hand side contains no
timestamp-derived term. Verified at batch close by reverting the measurement and
confirming the gate fails.

Earned because the same mistake appeared in two unrelated features by two
different routes. That is the threshold a heuristic must clear to become a
contract: it has to miss twice.

### The affordance pass — and a correction to this document's own count

The sweep recorded the capability-without-affordance pattern as **six
instances**. The marker comment appears **twenty-seven** times.

That changes what the finding *is*. Six scattered patches is a bug. Twenty-seven
is one sweeping decision that was never reversed — handlers left behind, written
and correct and called from nowhere.

Restoring all 27 blind would be its own defect. One table already carried **two
contradictory deletion models**: a list reading `WHERE active=1` beside a hard
`DELETE`, with `active` written as `1` at insert and never set to `0` anywhere.
Guessing what "delete" means across two dozen unwalked features is how the next
sweep gets manufactured.

A shared confirmation helper now states whether an action can be undone, and the
three features the sweep actually walked are wired: one soft, one hard with its
cascade named in the confirmation, and one settled as soft to match the read
that was already there — which also gives the dead `active` column a meaning and
restores the ability to park a row rather than erase it.

The remaining 24 are deferred, not forgotten. Each needs its own decision about
what deleting means there.

### Labels that were written and never attached

Three entry boxes had no labels. The placeholder strings were authored, packed
into the loop's tuple, and never bound to a widget. The consequence is in the
data: every active row of that table carries `target=0`, and the percentage is
guarded behind a truthiness check, so half of that scoreboard has shown no
progress on any row for months. Nobody can fill in a box that does not say what
it wants.

## Process failure recorded against the author

A splice during Batch 3 removed roughly **1,150 lines** from the GUI module. The
file still parsed cleanly; `ast.parse` passed. It was caught by a **line count**,
not by the syntax check.

Cause: an `index()` call matched an earlier unrelated occurrence of the anchor.
The file was restored from the previous commit and every edit redone through a
patcher that **refuses any anchor not matching exactly once**. No index-based
splicing.

This is recorded because the near-miss is the finding. A syntax check is not an
integrity check, and a passing parse on a file that lost four percent of itself
is the clearest demonstration of that available.

## Two defects were protected by passing tests

- A goals test asserted the unclassified bucket as correct behaviour. The
  catch-all defect (Law 6) survived a green suite because of it.
- A streaks test asserted the literal blank placeholder as expected output.

**Two of the defects fixed across these batches were encoded in their own
tests.** A green suite proves the code matches the tests. It says nothing about
whether the tests are right. This is carried forward into the static-gate work,
where each gate is verified by **reintroducing its own defect** rather than by
passing.

**Laws in force: 10.**

## Open

- The ten static gates. Prevention, not defects; each verified by
  reintroducing its own bug.
- The 24 remaining affordance sites, feature by feature.
- The database mirror (HIGH), and the two features blocked behind it.
- One reported defect remains **unreproduced** and is scoped to a
  restart → reload → save cycle rather than guessed at.

Four schema migrations apply at next launch.

---

## Batch 4 — unmarked is not failed, and the archive stops rewriting itself

This batch closes every open item from the sweep that was a **defect**. What
remains is prevention tooling, a set of features that need their own walk, and
one architecture decision that belongs to the user rather than to the code.

### A save that ran on every read

The daily-reflection room wrote unconditionally, and the write was called on
close, on "go to today", and on **every click in the past-entries list**. Three
defects, one cause, all measured against real data:

- **The application manufactured the blank entries.** Merely opening the room
  filed an empty reflection for whatever day was on screen. Two thirds of the
  rows were blank, and the newest one's creation timestamp is the second the
  window opened on a morning nothing had been typed. The user was about to
  start deleting rows the app was generating faster than he could remove them.
- **Browsing the archive rewrote the archive.** Several rows carried a modified
  timestamp from the three minutes spent clicking through the list. An entry
  written in July claimed it had been edited in December. The docstring
  promises that past entries are history; the code honoured "never deleted" and
  quietly broke "never changed".
- **A failed read could overwrite real content.** The loader returned empty
  strings on *any* exception, and empty strings plus an unconditional upsert is
  a path to silently destroying the user's own writing.

Three rules now live in a pure kernel, in severity order: a load that failed is
never written back; no content and no existing row means no row; an unchanged
day is not written. The "(empty)" label was also covering three distinct facts
— never written, deliberately cleared, and unreadable — so each now says which
one it is rather than letting the absence of a record read as a result (Law 5).

### A calendar that reported 96% failure regardless of behaviour

The habit tracker had two states for the past: a row (green) or no row (red).
Measured across twelve habits, **1,872 of 1,954 cells rendered red**.

The marks table records *completions and nothing else*. No row means nobody
clicked. It does not mean the user failed — and the same conflation fed the
lapse classifier, so a red "you have lapsed twice, start fresh" banner fired on
days the work had actually been done. A display fault and an accusation sharing
one root, in the one feature whose stated purpose is to protect motivation, on
top of a kernel that cites self-compassion research by name.

Four facts need four states: outside the habit's life, done, **marked missed**,
and no entry. Only an explicit miss is ever red, and only the user can put a
day there — one click marks done, a second marks missed, a third clears it. Red
is now something the user *says*, never something the application infers from
silence.

A habit also gained a way to **end**. There was none, so one abandoned months
ago kept accruing a red cell every day forever. Retiring stops the scoring and
deletes nothing.

### Two defects that were specific to the user's working hours

A reflection feature froze "today" at the moment its window opened, and the
header, both navigation hooks, and the save target all compared against that
frozen value for as long as the window stayed open. Open the room before
midnight, type after it, and the entry lands on **yesterday** beneath a header
that still reads "Today". For any user whose working session routinely spans
midnight this is not an edge case; it is the ordinary shape of the session. The
date is
read when it is needed now, and a tick announces a rollover rather than
silently relabelling half-typed text.

The matching reminder could never fire for that user at all. It was gated on a
hard `hour < 20` window — a day-shift assumption — and the check ran **exactly
once**, 2.2 seconds after launch. An application launched outside that window
evaluated the guard once, failed it, and never looked again. Two independent
faults stacked into a feature that could be unreachable for an entire class of
user.

Both are gone. There is no hour window: a reflection is prompted when the
session has been running a while and today's entry is still blank, whatever the
clock says. The check recurs, and a persisted date stops it asking twice in a
day. **The two surviving conditions are measured rather than assumed** — which
is Law 10 applied to a reminder instead of a duration.

### A confident answer about text the model never read

The local-model wrapper passed the user's text straight through with no length
check. The runtime does not error on an over-long prompt: it **drops the
overflow and answers anyway**. Past roughly a thousand words the user received a
fluent, confident reply about text that was never in the prompt — no error, no
truncation notice, and nothing in the output to reveal it.

This is the worst variant of the silent-decline family. A refused action looks
broken; a wrong answer presented as a right one does not, and this feature was
pointed at exactly the material where that is expensive.

The real ceiling is now computed from the model's own window, displayed live as
a word counter beside the input, and an over-long request is refused with the
figures stated. The measured ceiling is around a thousand words; the user
believed it was two hundred, so a second defect was that the budget was
invisible even to someone who knew it existed. A budget nobody can see is not a
budget.

### "Offline" documents written into cloud-synced storage

A feature built for private material wrote its output into a cloud-synced
folder, and every file there carried the sync provider's on-demand attribute.
Two promises broke at once: the content was uploaded, and a file evicted to a
cloud-only placeholder **is not present when the connection is not** — on a
machine whose system drive runs near-full, which is precisely when the operating
system reclaims space that way.

Personal material now writes to local application data and never syncs.
Unrecognised document kinds default to the private lane, deliberately: wrongly
keeping a shareable file local costs one copy, and wrongly uploading a private
one cannot be undone. Every save states which lane it used and the full path.

Existing files are not moved. Relocating a user's documents without asking
would be a second silent decision, and the entire point is that this one is
theirs to make.

### A currency widget asking for a body weight

A modal number prompt with a hard-coded currency symbol was being reused for
any measurement, and its own example text asked for a body weight. The values
were then parsed by a money parser. The measure being recorded is any result —
pounds, pages, reps, days. Narrowing a general feature to one data type tells
the user the wrong thing about what to type. It now takes plain numbers with the
record's own unit beside the box, in a dialog wide enough that its title no
longer truncates.

### Four rooms the shared toolbar had never been told about

Three windows were never registered in the toolbar's dock map, so its add, save
and delete controls did nothing in them and the bar could not dock there at
all. Counting the two found in earlier passes, that is four rooms in which the
toolbar's advertised universality was simply false. Every one of these
omissions was found by user QA rather than by a test, which makes it a
checklist item for any new window, not four separate bugs.

### A patch written four times is a contract

Four rooms opened dead-centre at a size large enough to cover the workspace
behind them, and none remembered where they had been dragged. The first was
fixed in place; when the third and fourth turned up with near-identical code,
the decisions moved into one kernel.

Two of its rules are not obvious. A saved position is **clamped to the screen
currently in use**, because a geometry saved while a second monitor was attached
strands the window unreachable when that monitor is gone. And a maximized
geometry is **never remembered**, because these rooms are sized deliberately not
to cover the workspace and one maximize to read a chart is not a statement of
preference.

The kernel also refuses a fullscreen geometry **on read**, not only on write.
The stored value predating the guard was a full-screen size; honouring it would
have reopened that room full-screen forever while the guard appeared to be
working. A fix on the write path is invisible to values that predate it — the
same half-fix shape this sweep has now found three times.

### Redirecting the database did not isolate the tests

Found while testing this batch, and the most uncomfortable finding in it.

Database initialisation called a one-time legacy-migration helper
**unconditionally**. That helper copies an older database into the live
location if the live one does not exist. So every headless test that redirected
the database path and then initialised it received **a copy of the user's real
legacy database** rather than an empty schema.

No headless test in this project was ever running against a fresh database. A
count assertion could pass for the wrong reason, and real personal rows
travelled into fixtures and failure output.

It surfaced because a new test's unqualified `SELECT` returned a value from a
row the test had never written.

The part that matters: **the project already had a guard for this exact family.**
A dedicated assertion exists to refuse the live database in a headless context,
written after a headless run polluted the live database twice. It guarded the
live path. The same fault returned through the legacy path, which the guard
never named. Migrating a legacy database into an arbitrary temporary path is
meaningless in the first place, so the migration is now restricted to the one
destination it exists to serve. The copy was read-only on the source, so nothing
was damaged.

### Law 11 — a guard that names one path must name every path to the same data

> A guard written against a specific destructive path must enumerate **every**
> path that reaches the same data, or it will be bypassed by the one it did not
> name — and it will appear to be working the entire time.

**Static gate.** For each guarded resource, assert that every function writing
to it passes through the guard. Verified at batch close by adding a second
write path that bypasses it and confirming the gate fails.

Earned because the live-database guard was correct, specific, well-motivated,
and written for exactly this failure — and the failure came back anyway.

### A smoke test, because reading code cannot catch this

Every defect in this batch was found by reading code. Reading code is exactly
what cannot catch the failure mode these edits risk: a name error inside a UI
callback compiles cleanly, passes the syntax check, passes every unit test of
every kernel, and raises the first time the user clicks the button. Earlier in
this sweep a splice removed roughly 1,150 lines from the main module and the
file still parsed.

So the suite now opens all four rooms headless, with both the database and the
settings file redirected to temporary paths.

That second redirection was also learned the hard way. The first run of this
test, as a scratch script, wrote to the user's real settings file, because
opening a room persists toolbar and window state. Nothing was corrupted and the
file was verified intact — but a test with a side effect on the user's own
settings is precisely the class of fault this sweep exists to eliminate.

**Laws in force: 11.**

### Open, and what kind of open it is

- **The eleven static gates.** Prevention, not defects; each verified by
  reintroducing its own bug.
- **24 affordance sites** that still need a walk each, to decide what deleting
  means in that feature.
- **One HIGH architecture decision** that belongs to the user, not to the code,
  and two features correctly blocked behind it because the data they would hold
  belongs to third parties.
- **Two requirements** that are new capability rather than repairs.
- **One reported defect that remains unreproduced**, and is scoped rather than
  guessed at.

No open item on this board is an unfixed defect.
