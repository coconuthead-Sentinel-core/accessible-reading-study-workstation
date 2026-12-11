# Batch 3 pseudocode — D-07, D-08, D-09

Written before the code, as the house rule requires. Each entry records
what was VERIFIED in the source, because the register misquoted one of
these and a design built on a misquote is a defect with paperwork.

---

## D-07 — the save never restates the life area

**Register said** the status reads `Saved goal: <title>`.
**The source says** (`:28391`, `:28396`):

```
f"{_verb} goal #{state['id']}: {gtitle}"
```

**`Saved goal` is not in this file at all.** The register quoted a string
that does not exist. The DEFECT is real anyway — neither line names the
life area — and `area_var.get()` is in scope three lines above, already
used to set `state["view_area"]`. A live mis-save is on record: a rebuilt
Financial worksheet stored as `life_area='mental'`.

```
PROCEDURE save-confirmation
    area <- area_var.get()                 // the badge the owner can see
    IF the goal has no readable target date THEN
        SAY  "<verb> goal #<id> in <area>: <title> — but it has NO TARGET
              DATE ..."                    // keep the existing warning
    ELSE
        SAY  "<verb> goal #<id> in <area>: <title>"
```

Confirmation-at-commit. Not a logic change — the app already filed it
correctly, it just never said where.

---

## D-08 — the calendar control echoes nothing until after the commit

**Verified layout.** `tie` is a horizontal frame holding, in pack order:
the `📅 Add next step to calendar on:` label (`:27971`), `day_e`
(`:27973`), and the `➕ Add to calendar` button (`:28133`). All
`side=tk.LEFT`.

The echo-AFTER-commit half is already fixed: D-02b made the status name
the real day and the real quadrant. What is still missing is an echo
BEFORE the press — the owner cannot tell which day the button will use
until it has already used it.

```
PROCEDURE echo-the-resolved-day
    day, reason, substituted <- resolve-planner-day()   // ONE resolver, D-02b
    IF day is NULL THEN
        SHOW  "⚠ " + reason          in the warning colour
    ELSE IF substituted THEN
        SHOW  "→ " + day + " (" + reason + ")"   in the warning colour
    ELSE
        SHOW  "→ " + day             in the muted colour

    CALL it on every KeyRelease in day_e, and wherever the goal's
    target date already triggers _sync_calendar_day
```

**Tk trap (Law 6).** The echo label packs **LAST** inside `tie`, so if
the row runs out of width the LABEL is starved — never the button.
An informational widget must starve before a control. **The vertical
layout is NOT touched:** the "control sits below a long worksheet" half
of this ticket is a real-screen judgement and stays the proprietor's
UAT, because a headless probe has passed on this very page while real
clicks failed.

---

## D-09 — the three-slot editor hides a fourth measure

**Verified.** The editor loops `for i in range(3)` (`:29372`) while the
room's `_leads_today()` (`:11428`) runs `SELECT ... WHERE active=1` with
**no limit**. A fourth active measure is therefore rendered in the room
and is unreachable in the editor — not editable, and not retirable,
because retiring is "leave the box empty" and it has no box.

**This is Law 11 wearing another coat:** the room reads every row, so the
editor must reach every row. The 2–3 cap is correct DOCTRINE and stays
as guidance in the label — it must not be enforced by making existing
data invisible.

```
PROCEDURE lead-editor
    measures <- SELECT id, text FROM lead_measures WHERE active=1
                ORDER BY sort_order, id
    ON FAILURE: breadcrumb it AND say so on screen, THEN STOP.
                // it used to be `except Exception: measures = []`,
                // which drew an empty editor over existing measures --
                // and saving that empty editor RETIRES ALL OF THEM.

    extra <- max(0, count(measures) - 3)

    // --- Tk trap, Law 6: pack the button row BEFORE the body ---
    // Tk starves the LAST-packed widget. The window is a FIXED 480x340
    // and the button row packs last today, so every extra row would push
    // 💾 Save off the bottom. This dialog has ALREADY shipped once with
    // a working _save() and no way to call it; that is FB-015's shape --
    // the control exists, every assertion passes, the owner cannot see
    // it. So: grow the window by one row-height per extra measure AND
    // pack the buttons bottom-first.
    window height <- 340 + 34 * extra
    PACK button row  side=BOTTOM
    IF extra > 0 THEN
        SHOW "Doctrine is 2–3 leads; you have <n> active. All <n> are
              editable here — empty a box to retire that measure."

    FOR i IN 0 .. (3 + extra - 1)
        render slot i, prefilled from measures[i] when it exists
    END FOR

    // _save already iterates `slots` and writes sort_order=i, so it
    // needs no change: it covers the extra rows for free.
```
