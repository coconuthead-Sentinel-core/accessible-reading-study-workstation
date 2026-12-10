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
