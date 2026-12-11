# Eisenhower Triage — A1 Filing System — OPEN DEFECT REGISTER

```yaml
doc_id: SPD-FOREMAN-EISENHOWER-003
title: Complete open-defect register, Eisenhower/A1 triage
zone: HEAVY
cognitive_load: 9
timestamp: 2026-12-10T00:00:00Z
status: ACTIVE
author: Shannon Brian Kelley (Falcon One) / Claude, shop foreman (Falcon Two)
version: v001
naming: SPD-FOREMAN-eisenhower_defects_2026-12-10_v001
parent_ledger: docs/wiki/Shop-Punch-List.md
sources_walked: [qa_debug breadcrumbs, Shop-Punch-List.md, QA_SWEEP_2026-12-05_GATES.md, SHOP_LOG.md]
```

Ordered by Falcon One, 2026-12-10: *"what other bugs are on the punch
board … get a full list, as comprehensive as possible."* Walked under
`shop-defect-laws` Law 8 — breadcrumbs, then the punch list, then the
sweep's own build order.

**Scope note, stated so the list is honest.** This register holds
**DEFECTS ONLY** — things that behave wrongly. Feature backlog (#6
Vault Catalog, #7 script export, #11 room signs, #12 Prompt Fragment
Vault, #13 Progress Observatory, #14 Store release) and measurement
tasks (#10 SUS baseline) are real work but are **not bugs**, and are
listed at the end so the count is not inflated.

---

## ⚠ CORRECTION — independent review WO-004, same day

**This register was reviewed by an independent contributor within hours
of being filed, and it did not survive.** The findings below are the
maintainer's, verified against this checkout, not taken on the
reviewer's word. Recorded in place rather than quietly edited, because a
register that was wrong once and shows no scar teaches nothing.

| # | What I claimed | What is true |
| --- | --- | --- |
| 1 | D-02's root cause is at `:25058` / `:25259` | **FALSE.** `:25058` is a commentary-save status line; `:25259` packs a notes title entry. `_add_to_calendar` is at **`:27963`**, the flow-carry at **`:28267`**. **I copied both numbers out of punch #21 and never re-read them.** |
| 2 | The flow-carry hardcodes `date.today()` and ignores the field | **OBSOLETE.** `lyceum/flow_carry.py:158` `carry_day()` already returns the target date when it is in the future. The code was refactored after punch #21 was written. **The real defect is different and worse-shaped: `_save_goal` never reads `day_e` at all** — verified, zero references in the whole function. The reviewer found the actual bug by reading the code I only quoted. |
| 3 | D-05 (scroll affordance) is open and delegable | **ALREADY FIXED, 2026-12-05.** `_ftext` at `:27841` builds the scrollbar and shows it only when text is hidden — the GATE-30 **G6** fix, carrying the owner's own words in its comment. **I was one message away from assigning a contributor work that was finished five days ago.** |
| 4 | D-06 is `study_db.py:800-801`, the fresh schema broadly | **TOO BROAD.** Those lines are `memory_cards` only, and that table *is* still born in the old vocabulary. But `grid_cards` (`lyceum/grid_cards.py:87`) is already `DEFAULT 'HEAVY'` / `CHECK (zone IN ('LIGHT','MEDIUM','HEAVY'))`. A fresh grid is not affected. |
| 5 | **12 open defects** | **NOT SUPPORTABLE.** D-10 is labelled "NOT YET A DEFECT" **in my own text**. D-11 and D-12 are an unmerged draft branch and a one-line doc edit. D-05 is fixed. The honest figure is **8**. I padded a defect count while claiming in the same document to be guarding against an inflated one. |
| 6 | **S-08 — five life gates never walked, "the largest unknown on the board"** | **FLATLY FALSE.** `qa_debug.log` holds `goals-enter` for all five: family 5, mental 8, physical 10, social 3, spiritual 9 — **35 entries.** I wrote "never been looked at" about rooms the log shows him walking through repeatedly. |
| 7 | D-02 and D-08 | **THEY CONTRADICT EACH OTHER.** D-02 calls the mechanism guilty; D-08, four rows later, says "the mechanism is correct." Both are in the same table, filed the same hour. |

**And one thing the review found that strengthens D-01:** every one of the
**67** `goals-enter` events in the log reads `form=cleared`. The form is
not cleared only when switching gates — **it is cleared on every entry to
the Goals page.** D-01 is real, more frequent than I described, and my
pseudocode aimed at the wrong trigger: `_show_goals` (`:14983`) returns
early when the page is already showing, and the Life-area menu
(`:27643`) only sets `area_var`, so the gate-to-gate switch I designed
around is **not the path that clears the form.**

**Confirmed as filed:** C3's core (the app's one `DELETE FROM goals` does
write no breadcrumb — though two more exist in `tests/test_gate07_migration.py`),
C4 (the duplicate record — though the duplicated item is *stale*, not
open), C6 (the seven non-defects, with a live trademark string sitting
inside the Store epic), C7 (the gate runs clean), B3 (leaving GATE-30 G1
unreproduced was the right call), and B4's **principle** — compare
against the loaded baseline, never against empty.

**Where the reviewer corrected my judgement, not just my facts:** my
ordering argument for D-03-before-D-01 was **backwards**. D-01 is verified
by whether the switch is intercepted; D-02 by the planner row's `day`.
Neither needs a goal-delete breadcrumb to be testable. D-03 is worth
doing because an unlogged destroy already cost 40 minutes — not because
the other two depend on it. I had reasoned from a conclusion.

**Status of this document: SUPERSEDED IN PART.** Trust the incidents, not
the line numbers or the count. The underlying faults — the form clearing
on entry, the save path ignoring the calendar field, and the silent
delete — are all real and all confirmed.

## 1. DO NOW — urgent AND important. Data loss or data wrong.

| ID | Defect | Evidence | Why Q1 |
| --- | --- | --- | --- |
| **D-01** | **Walking through a gate silently discards an unsaved worksheet.** No warning, no undo. The owner filled Why, Obstacles, Skills, People and a four-line plan for the Financial gate, clicked to another gate on the foreman's own instruction, and lost all of it. | Punch #28, paired QA walk 2026-11-29 | **The largest find of that walk.** Destroys work the user has already done, with no signal. Violates Law 3 twice over — the decline is silent AND the loss is silent. |
| **D-02** | **The calendar date is accepted and then ignored.** "📅 Add next step to calendar on" validates a date, and the planner row lands on **today** regardless. Confirmed in the field twice (set 11-20 → landed 11-18; set 11-21 → landed 11-19). | Punch #21. **ROOT CAUSE LOCATED:** `_add_to_calendar` at `sentinel_personal_development.py:25058` is innocent; the flow-carry path at **~:25259** hardcodes `today = date.today()...` and inserts on today, ignoring the field. | Data is silently WRONG, not merely missing. The fix is already scoped: pass the chosen date into the flow-carry call, fall back to today only when the field is empty. **Gate owed:** headless test sets a non-today date, saves, asserts the planner row's `day` matches. |
| **D-03** | **Deleting a goal writes no breadcrumb.** `DELETE FROM goals WHERE id=?` is the only destructive statement against that table. It confirms first, then leaves no trace in `qa_debug.log`. | Punch #27, paired QA walk 2026-11-29 | **It has already cost 40 minutes.** The foreman found `goals` at zero rows with 48 orphaned `goal_checkins`, could not account for it, and invoked the data-loss stop. Law 1 cannot run on a table with no breadcrumbs. |
| **D-04** | **GATE-30 G1 — silent partial save.** A goal's target date was lost on Career id=5. | `QA_SWEEP_2026-12-05_GATES.md` #882; ranked **2nd** in that document's own build order | Data loss class. **STILL UNREPRODUCED** — scoped to restart → reload → save, deliberately not guessed at. Reproduction is the deliverable here, not a fix. |

## 2. DELEGATE — bounded, verifiable, safe for a contributor

| ID | Defect | Evidence | Why delegable |
| --- | --- | --- | --- |
| **D-05** | **Long-form text boxes scroll with no affordance.** The Obstacles field held four lines, showed the last two, and gave no scrollbar, fade, or any sign there was more above. | Punch #25 **= GATE-30 G2** (ranked 5th). One helper fixes every instance. | Self-contained, one shared helper, and the acceptance test is mechanical. **Already caused harm:** the foreman read a clipped screenshot and reported two lines MISSING that the owner had in fact typed. |
| **D-06** | **A fresh database is created with the pre-QA-19 tier vocabulary** — `study_db.py:800-801` still emits `DEFAULT 'GREEN'` and `CHECK (zone IN ('GREEN','YELLOW','RED'))`, then the migration at 1285+ rebuilds the table. | Found 2026-12-10 while scoping WO-001 | Self-healing, therefore **latent not biting**. Small, schema-local, fully testable. Deliberately not bundled into WO-001 to keep that review surface honest. |

## 3. DEFER — real defects, lower harm, next round

| ID | Defect | Evidence | Why deferred |
| --- | --- | --- | --- |
| **D-07** | **Nothing restates the life area at the moment of saving.** The badge sits mid-form; `Saved goal: <title>` never names the area. | Punch #29 | Demonstrated live — a rebuilt Financial worksheet was saved as `life_area='mental'`. **The app did exactly what it was told.** Confirmation-at-commit, not a logic fault. |
| **D-08** | **The calendar date control sits below a long worksheet and echoes nothing back** until after the task is committed. | Punch #26, low severity | **The mechanism is correct** (see D-02). This one is pure layout and ordering. Fix after D-02 or the test will chase the wrong thing. |
| **D-09** | **GATE-25 M4 — the three-slot lead editor hides a fourth measure.** | Sweep record | Latent. Not biting until a fourth lead measure exists. |
| **D-10** | **Review Delete — 18 `ftb-review: DELETE claimed` breadcrumbs**, 2 cleared, 16 refused across nine past dates, five re-pressed inside 1.3s. Code inspected: `_review_remove_from_toolbar` **does** breadcrumb and **does** speak its refusal. | Punch #18 | **NOT YET A DEFECT.** One owner answer decides it: working-as-designed, or an invisible-state recurrence (that class stands at 10 marks). Needs Falcon One, not code. |
| **D-11** | `origin/antigravity/reader-sash-lifecycle` — WIP draft, reviewed, **4 revision items returned**. Suite clean, no regression. | Maintainer review 2026-12-10 | Author labelled it a draft. Tk lifecycle defects pass tests and fail on the owner's screen — needs a real click first. |
| **D-12** | `origin/antigravity/feature-catalog-bills` — one-line doc edit, unmerged and parked. | — | Trivial, but it is a push to a public `main`. |

## 4. SCHEDULE — queued behind a named trigger

| ID | Item | Trigger |
| --- | --- | --- |
| **S-01** | **GATE-24 — the whole personal database is continuously mirrored into cloud storage.** HIGH. | **The proprietor's decision, not the foreman's.** Fixing it MOVES HIS LIVE DATA. **REQ-HOME-02/03 are hard-blocked behind it** — contacts and quotes are the first records belonging to third parties. |
| **S-02** | Branch protection ruleset on `main`. | Falcon One's GitHub sign-in. Three unreviewed pushes landed today through the door it would have closed. |
| **S-03** | Read the first honest CI run (`6668edc`, `68206c3`). | `gh` installed (needs a UAC approval) or the Actions tab. |
| **S-04** | **The red-plum static gate**, owed since 2026-11-17: a headless test asserting the live-install path and repo slug in the wiki resolve to this checkout and this remote, and that any test count quoted in docs matches the suite. | After D-01..D-03. Today's six-way doc-count drift was this exact class. |
| **S-05** | **The eleven static gates** from the batch sweeps — prevention tooling, each verified by reintroducing its own defect. | A build-tooling pass of its own. |
| **S-06** | **The 24 unwalked affordance sites.** | Not a defect queue — a DESIGN queue. Each needs a per-room decision on hard vs soft delete and cascade semantics. |
| **S-07** | REQ-TC-01, REQ-ST-01. | New capability, not defects. Blocked on the measured-duration work. |
| **S-08** | **Five life gates still unwalked** — Family, Mental, Spiritual, Physical, Social. | Owner-driven QA. Every gate walked so far produced defects; these five have never been looked at. **This is the largest unknown on the board.** |

---

## NOT DEFECTS — listed so the count above stays honest

Feature backlog: **#6** Vault Catalog · **#7** script-export pipeline ·
**#11** room signs · **#12** Prompt Fragment Vault · **#13** Progress
Observatory · **#14** Store-release hardening.
Measurement task: **#10** SUS baseline (Law 7, target ≥85).

## Paperwork finding, filed while building this register

**Punch #25 and GATE-30 G2 are the same defect recorded twice**, in two
documents, with no cross-reference. That is the "paperwork drifted from
reality" red plum behaving exactly as the board predicts: a fact written
in prose in two places with no single source of truth. Cross-referenced
here; **S-04 is the gate that would stop the next one.**

## Count

**12 open defects** (D-01..D-12) · **8 scheduled items** (S-01..S-08) ·
**7 non-defects.** Four of the twelve are data-loss or data-wrong class,
and all four are in DO NOW.

---

## D-14 — NEW TICKET, filed 2026-12-10. The second delete door.

**Found by the maintainer** while applying the reviewer's own rule —
*re-read line numbers after your own commit.* Grepping the delete confirm
at HEAD returned **two** hits, not one.

| Door | Line | Table |
| --- | --- | --- |
| `_delete_goal` | `:28384` | `goals` — **D-03, fixed** |
| `_delete` (V2MOM panel) | `:10455` | `v2mom_goals` — **this ticket** |

Three defects on the second door, verified at `32aca55`:

```python
def _delete():                              # :10451
    gid = self._v2mom_current_id
    if gid is None:
        return                              # bare silent return
    if not messagebox.askyesno("Delete goal", "Delete this goal?"):
        return                              # names nothing
    self._v2mom_delete(gid)
    _new(); _refresh_list()

def _v2mom_delete(self, gid):               # :10280
    try:
        self._db_exec("DELETE FROM v2mom_goals WHERE id=?", (gid,))
    except Exception:
        pass                                # destructive failure SWALLOWED
```

1. **`if gid is None: return`** — a bare silent return. **The exact
   pattern GATE-32 P2 fixed on the other delete door**, and the pattern
   Law 3 exists for.
2. **No breadcrumb on commit** — D-03's class, unfixed here.
3. **`except Exception: pass` around a `DELETE`.** **A failed delete
   reports as success.** The caller then runs `_new()` and
   `_refresh_list()` regardless, so the form clears, the row **comes back
   in the list**, and there is no error, no log line and no status
   message. The owner sees a delete that did nothing and has no way to
   find out why.

**Ordered within the ticket:** the swallowed `DELETE` goes first, ahead of
the missing breadcrumb, **because it reports success.**

**Scope ruling (independent review, WO-008):** its own ticket, and it does
**not** jump ahead of D-03. Different table, different panel, no cascade
and no planner residue — folding it into D-03 would make one reviewable
fix into two unreviewable ones.

**Law 11, sixth instance on 2026-12-10.** The shop was one commit away
from adding breadcrumbs to one destructive door while a second one
swallowed its own failures.

---

# CLOSE-OUT — 2026-12-10, end of shift

| ID | Defect | State |
| --- | --- | --- |
| **D-01** | Worksheet destroyed on every re-entry (67 confirmed in the log) | ✅ **FIXED** `b980830` |
| **D-02a** | `_user_typed` never reset | ✅ **FIXED** `7ceeecf` |
| **D-02b** | Two planner doors reading different fields; status named the wrong day *and* quadrant | ✅ **FIXED** `7ceeecf` |
| **D-03** | Goal delete left no trace | ✅ **FIXED** `c089052` |
| **D-05** | Scroll affordance | ✅ already fixed 2026-12-05 (`_ftext`) |
| **D-06** | Fresh `memory_cards` in old vocabulary | ✅ **FIXED** `7ceeecf`, both migration directions verified on real files |
| **D-12** | Feature-Catalog entry | ✅ **MERGED** `eb20bcd`, every claim verified, branch deleted |
| **D-13** | Save path filed planner rows without `goal_id` | ✅ **FIXED** `b980830` |
| **D-13b** | ➕-then-Save on an unsaved goal wrote two rows | ✅ **FIXED** `7ceeecf` |
| **D-14** | Second delete door: failed delete reported as success | ✅ **FIXED** `7ceeecf` |

**Suite: 1247 / 0 failures / 0 errors / 0 skipped.** Gate exit 0.

## What remains, and who owns it

| ID | Item | Owner |
| --- | --- | --- |
| **D-04** | GATE-30 G1 — silent partial save, **unreproduced** | Needs a reproduction before any code. **See the note below.** |
| **D-07** | Life area not restated at save | DEFER |
| **D-08** | Calendar control's layout and echo | DEFER |
| **D-09** | GATE-25 M4 — latent fourth lead measure | DEFER |
| **D-10** | Review-Delete field observation | **The proprietor's answer**, not code |
| **D-11** | `antigravity/reader-sash-lifecycle` | WIP, 4 revision items. **Branch kept** — deleting it destroys unmerged work, and a Tk lifecycle change needs a real click first |
| — | **The real-screen walk on the Goals page** | **The proprietor's UAT.** A headless gate has passed here before while real clicks failed |

## A lead on D-04, found while fixing D-03

The record cites *"48 orphaned `goal_checkins`"* surviving a delete nobody
could account for. **`goal_checkins` is `ON DELETE CASCADE`
(`study_db.py:755`) with `PRAGMA foreign_keys = ON` (`:1371`), so a normal
delete cannot leave any.** Those rows therefore came from a path where the
pragma was off, or predate the cascade. **That may be the same incident as
D-04.** Worth settling before anyone tries to reproduce G1 blind.

## The law of the day

**Law 11 — a guard that names one path must name every path to the same
data — was the right answer SIX times**: the study-DB redirects, the two
planner doors, the missing `goal_id`, the `_user_typed` flag, the two
dependent tables in the delete, and the two delete doors. Our own law,
earned on this floor, and the foreman failed to reach for it every time.

## Three blind gates written today, all caught by reintroduction

1. A breadcrumb gate that **matched its own docstring** (the prose quoted
   the string it scanned for).
2. A helper that looked up bare function names — **`_load` and `_delete`
   are each defined SIX times**, so two gates silently tested a different
   panel. The helper now **refuses an ambiguous name**.
3. `assertIn("Name", dumped)`, **true no matter what**, because
   `ast.dump` of that call contains `Name(id='messagebox')`. Found only by
   reintroducing the defect and watching the gate **pass**.

**Checking that a gate is green is not checking that it works.**

---

# FINAL — 2026-12-10, board clear of codeable work

| ID | Defect | State |
| --- | --- | --- |
| **D-07** | Save never named the life area | ✅ **FIXED** `064f3c3` |
| **D-08** | Calendar control echoed nothing before the press | ✅ **ECHO FIXED** `064f3c3`; layout half is UAT |
| **D-09** | Three-slot editor hid a fourth measure, **and** a failed read offered to delete them all | ✅ **FIXED** `064f3c3` |
| GATE-25 **M2** | `_lag_delete` with no call site | ✅ was already fixed (`:11608`) |
| GATE-25 **M3** | Lead/Lag unregistered with the toolbar | ✅ was already fixed (`:1770`) |

**Suite: 1252 / 0 failures / 0 errors / 0 skipped.** Gate exit 0.

## Every codeable defect on this board is closed.

What is left is not code:

| ID | Item | Owner |
| --- | --- | --- |
| **D-04** | GATE-30 G1 — silent partial save | **Unreproduced.** No fix without a reproduction. Lead: the "48 orphaned `goal_checkins`" cannot come from a normal delete (`ON DELETE CASCADE`, pragma on), so they predate the cascade or came through a path without it — possibly the same incident |
| **D-08** (half) | The control's vertical position | **Proprietor's UAT** |
| **D-10** | Review-Delete observation | **Proprietor's answer** |
| **D-11** | `antigravity/reader-sash-lifecycle` | Branch **kept** — unmerged work, 4 revision items |
| — | Goals-page walk; delete-confirm read | **Proprietor's UAT** |

## The register misquoted itself, twice in one day

D-02's line numbers pointed at a commentary status line and a notes
title. D-07 quoted a status string — `Saved goal: <title>` — that **does
not exist in the file.** Both defects were real; both tickets described
code that was not there. **The rule earned: a defect register is
paperwork, and paperwork is checked against the source before a design
is built on it.**

## Five blind gates in one day

The docstring text-scan · a helper looking up a name defined **six
times** · `assertIn("Name", dumped)` where `ast.dump` always contains it
· `winfo_y()` that is always 0 · `winfo_children()` returning unpacked
widgets.

**Every one found by reintroducing the defect and watching the gate
pass. Not one by reading a green result.**

---

# WO-010 — reopened and new, 2026-12-11

The 2026-12-10 close-out above stands as written. **Codex's independent
audit then found seven defects in that work, and I verified all seven
against the source.** One of them I wrote on the 10th. Nine of the 28
gates I wrote that day cannot fail. The close-out was honest and it was
premature.

## DO NOW

| # | ID | Defect | State |
| --- | --- | --- | --- |
| **A1-01** | **W-01** | **🗑 Delete destroyed an unsaved worksheet** — no confirmation, explanation afterwards. Same family as D-01, on a destructive button | ✅ **FIXED** this commit |
| **A1-02** | **W-11** | **The goal list overwrites a half-typed worksheet.** `_on_select` (`:28303`) calls `_load` with **no dirty check**. The Review room's `_on_select` calls `_save(silent=True)` first — same shape, two rooms, one guard | **OPEN** — found by Grok |
| **A1-03** | **W-12** | The **stale-id delete exit** (`:28635`) also clears the form, losing edits to a loaded goal | **OPEN** |
| **A1-04** | **W-02** | Save reports failure after the goal is written; the unreadable-date refusal **does not stop the insert** → *"the Planner for None"*. **My defect, 2026-12-10** | **OPEN** — fix is the `RETURN` inside PR #54's `landed` branch |

## URGENT

| # | ID | Defect | State |
| --- | --- | --- | --- |
| **U-01** | **W-03** | The typed-date flag sees **keystrokes only** — paste, prefill and New all miss it | **OPEN** |
| **U-02** | **W-04** | Scoreboard save **commits partially**. Fix uses the **existing** `_db_transaction` | **OPEN** |
| **U-03** | **W-05** | Two connections both insert the **same planner row** (check-then-act) | **OPEN** |

## SCHEDULE / DELEGATE

| # | ID | Defect | State |
| --- | --- | --- | --- |
| **S-01** | **W-06** | D-07's area message is **overwritten** by the carry status | **OPEN** |
| **S-02** | **W-07** | D-09 truncates above the window height — 30 measures, 12 mapped, last **1 px** | **OPEN** |
| **S-03** | **W-08** | V2MOM delete reports success on **zero rows** | **OPEN** |
| **S-04** | **W-09** | **Nine gates that cannot fail** | **OPEN** — each ships with its ticket |
| **S-05** | **W-10** | Four of my own overstated claims | **OPEN** |

## Law 11 stands at EIGHT

Study-DB redirects · two planner doors · the missing `goal_id` · the
`_user_typed` flag · two dependent tables in a delete · two delete doors
· **the second `_clear_form` caller (W-01)** · **the goal list (W-11)**.

**I declared it closed at six. It was not.** Two more paths to the same
data, and both were found by someone standing somewhere else.

## Corrections to this register

- **"29 commits"** → **22 reachable, 19 first-parent.** `git log --since`
  swept in commits from before the range. Verified.
- **"an empty editor would have retired every measure"** → **it could
  not.** Every slot has `measure_id = NULL` and the retire branch
  requires one (`:29505`). The read-failure refusal is still right; the
  justification was inflated.
- **"67 cleared worksheets"** → 67 `form=cleared` events. **Nobody
  counted how many held typed text.** The defect is real; the number
  proves clears, not losses.

## WO-010 CLOSE-OUT — one sprint, 2026-12-11

The proprietor's order was explicit: *"After the code is been reviewed.
And you're sure that all bugs are identified? Please code it. The bug
fixes all of them. In one. At one time. In one sprint."* So all twelve
went in one pass rather than one ticket at a time.

Every row below was verified by **inserting the fault back and watching
the gate go red**, then restoring the file and byte-comparing it. A fix
with no falsifiable gate is listed as such, with the reason.

| Item | Fix | Evidence |
| --- | --- | --- |
| **W-01** | Declined delete keeps the draft and says so | Real-widget test types a marker, invokes Delete, reads it back. Restoring `_clear_form()` → RED |
| **W-02** | The `return` inside the unreadable-date branch | Status asserted, not the row count — `planner_tasks.day` is `TEXT NOT NULL`, so the count is 0 either way. Removing the `return` → RED |
| **W-03** | `_user_typed` is a **variable trace**, not a key binding | A paste with no keystroke now registers. Proof the old mechanism was unobservable: `event_generate("<KeyRelease>")` on that widget left the flag **False** |
| **W-04** | Scoreboard save on the existing `_db_transaction` | Second statement forced to fail → **0 edits on disk**, dialog still open. `except` sits **outside** the `with`, because a caught exception is a clean exit and a clean exit commits |
| **W-05** | `ux_planner_goal_day` UNIQUE index + detach-not-delete migration | Two connections raced: one inserted, one **refused by the index**, 1 row. Migration on a pre-index DB: **0 rows deleted**, the **newer** plan kept, the older **detached and still on the day** |
| **W-06** | ONE status write, composed | Final visible status asserted. First version of the gate passed with an EMPTY area (`"goal #1 in :"` satisfied `\S`) — replaced with a comparison to the real area |
| **W-07** | Bounded viewport; button row outside it | 30 measures: **527 px on a 617 px screen**, 30/30 packed, shortest entry **30 px** (Codex measured **1**), Save **34 px** |
| **W-08** | `cursor.rowcount`, three outcomes, confirm names the **stored** vision | `"missing"` on a row that is not there, `"deleted"` on one that is. Caller rewritten too — `if not ...` could never fire against a string |
| **W-09** | Blind gates replaced | D-03 now reads what `askyesno` is **handed**; D-06 now migrates a database built with the **real** old vocabulary; W-03 has a result gate |
| **W-10** | Overstated claims corrected; **49 leaked paths** redacted | See below — this one grew |
| **W-11** | Goals list click asks before discarding a draft | **Structural gate, declared as such.** The listbox never becomes mapped outside the real workspace, in six configurations, so the event cannot be delivered. Verified to fail when the guard is removed. **Owner's click is on the UAT list** |
| **W-12** | Stale-id delete keeps the form, drops the id | Real-widget test. Restoring `_clear_form()` → RED |

### W-10 was filed as one path. There were forty-nine.

The ticket said "fix the WO-002 absolute path", singular. A sweep found
the owner's Windows account name in **49 places across 15 files** of a
**public** repository. Fixing one and leaving forty-eight is the exact
shape of Law 11, so all of them went, and a gate now fails the build if
another appears.

Two honest limits on that:

* **The name is already public.** It is gone from the working tree, not
  from git history, and this repository has been public throughout.
  Nothing here undoes that.
* **Three were left on purpose.** `sentinel_personal_development.py`
  carries three functional path defaults. Changing them changes where
  the app looks for the owner's books and excerpts — a behaviour change,
  not on this defect list. They are allowed by name in the gate and
  filed as a portability item: **the app as written cannot run for
  anybody else.**

### A no-op on his data, confirmed before shipping

W-05's migration rewrites `planner_tasks`. His live database was read
**read-only** first: **120 planner rows, 0 linked to a goal, 0 duplicate
(goal, day) pairs.** The migration detaches nothing on his machine; only
the index is created. His records are untouched.

### What this sprint taught, at my own expense

Three gates written **today** could not fail, and each was caught the
same way — by inserting the fault and watching the gate pass:

1. An area-check satisfied by a colon.
2. A W-02 check asserting a row count that is zero either way.
3. A fixture using `AMBER`, a tier that **never existed**, which made
   the migration's replace find nothing and reported an app defect that
   was my own invention.

And a fourth lesson that is not about a gate at all: thirteen tests
passed under `pytest` on their file, passed under `unittest` on their
file, and **three failed in the full suite** — they each built their own
`tk.Tk()` and were second Tcl interpreters by the time they ran.
`tests/gui_base.py` warns about precisely that in its header. **A test
that passes in isolation has proved something about isolation.** Filed
as AGENTS.md points 12 and 13.


---

## WO-011 close-out — 2026-12-11, shipped `9821c05`

The stage-4 audit of WO-010 found six defects in work that had passed
its own gates. All six are fixed, each with an acceptance check verified
by fault insertion. Suite `ran 1293 | failures 0 | errors 0 | skipped 0`.

| Item | Defect | Proof it is fixed |
| --- | --- | --- |
| W-05a | migration committed the detach without the uniqueness rule | plant an index of the right name with an inverted predicate: detach rolls back, gate stays shut |
| W-05b | duplicate guard read for an index name SQLite never emits | force the race: reports `duplicate`, 1 row survives, manual tasks still stack |
| W-07b | focus handler defined, never bound, never ran once | 30/30 rows registered; focusing the last row moves the canvas 0.0 → 0.685 |
| W-11b | edits to a **saved** goal discarded silently | edit a saved goal, click away: asks, edit survives, highlight returns |
| W-09b | zone gate read the table definition, not the rows | seed GREEN/YELLOW/RED, assert three distinct tiers |
| W-10b | close-out claimed 49/15; the range holds 37/13 | figure frozen as a literal |
| W-09c | two more date refusals named no example (found in passing) | Law 11 + a static gate: no dialog shows the pattern unfilled |

**Two of my own, caught before shipping.** The loop-breaker gate passed
with the loop breaker deleted — it clicked a clean form, and a freshly
loaded form is not dirty. And the first fix for the duplicated Batch-3
tests split the fixture into a mixin, which ran `setUpClass` twice,
built a second Tcl interpreter, and broke three tests in two files.

**The expensive one.** Three tests passed alone and failed in the suite
reading every Tk variable as `""` — the app's `StringVar`s attach to
`tkinter._default_root`, so once another test owned a root the widgets
showed one variable while the test read another. Nothing raised.

Law 11 now stands at **nine**.
