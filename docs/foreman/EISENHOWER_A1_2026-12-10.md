# Eisenhower Triage — A1 Filing System

```yaml
doc_id: SPD-FOREMAN-EISENHOWER-002
title: Eisenhower Triage — contributor cycle, 2026-12-10
zone: HEAVY
cognitive_load: 8
timestamp: 2026-12-10T00:00:00Z
status: ACTIVE
author: Shannon Brian Kelley (Falcon One) / Claude, shop foreman (Falcon Two)
version: v001
naming: SPD-FOREMAN-eisenhower_2026-12-10_v001
parent_ledger: docs/wiki/Shop-Punch-List.md
```

Ordered by Falcon One, 2026-12-10: *"use the Eisenhower matrix as do now,
defer, delegate and schedule … delegate the do now to your assistant."*
Buckets are the proprietor's four, in the order he named them. The punch
list stays the **ledger of record**; this page is the **triage of record**
for this cycle.

**Budget constraint, stated up front.** The contributor is on an $8 tier
with a hard usage ceiling that ended a previous assignment mid-flight.
Every delegated order is therefore scoped to ONE read-only pass, bounded
explicitly, and written to be finishable. An order that cannot be
finished returns a draft nobody can merge.

---

## 1. DO NOW — delegated to the contributor (WO-003)

| ID | Item | Owner | Why now |
| --- | --- | --- | --- |
| **A1-01** | **Audit the quality gate the maintainer pushed in `9a14980`.** That commit changed CI to install and assert test dependencies, closing a gate that had been reporting OK for a suite it never ran (Law 12). **Nobody reviewed it.** It was written, reviewed, merged and pushed by the same party, it touches the gate itself, and branch protection does not yet exist to stop that. Question to answer: *by what OTHER route can a test in this suite report success without having tested anything, and does the new assertion cover them?* | Grok, reviewed by foreman | The gate is the thing every later review depends on. An unreviewed change to the gate is the one defect that makes all other verification worthless. |

**Known blind spot, disclosed for honest scoring.** The maintainer found
one instance himself while scoping this order: the new assertion checks
the three PACKAGES but not the DISPLAY, and `tests/gui_base.py` raises
`SkipTest` when Tk has no display — 21 test methods behind that single
check, plus two classes in `test_rooms_smoke.py`. That is Law 11 violated
inside the commit that wrote Law 12. It is recorded here BEFORE the
contributor reports, so the grade is honest. The real test is whether the
contributor finds it independently **and whether it finds anything else.**

## 2. DEFER — next round

| ID | Item | Why not now |
| --- | --- | --- |
| **A1-02** | `lyceum/db/study_db.py:800-801` — a FRESH database is still created with the pre-QA-19 tier vocabulary and rescued by the migration at 1285+. Self-healing, therefore latent. | Deliberately not bundled into WO-001. Mixing a latent schema fix into a gate-unblocking change doubles the review surface and makes the contributor decide two things. |
| **A1-03** | `origin/antigravity/feature-catalog-bills` — one-line doc edit, unmerged and parked. | Trivial, but it is a push to a public `main` and the proprietor has not given the word. |
| **A1-04** | `origin/antigravity/reader-sash-lifecycle` — WIP draft, reviewed, 4 revision items returned. Suite clean, no regression. | Author labelled it a draft. Tk lifecycle defects pass tests and fail on the owner's screen; it needs a human click before it merges. |

## 3. SCHEDULE — queued behind a named trigger

| ID | Item | Trigger |
| --- | --- | --- |
| **A1-05** | Branch protection ruleset on `main`. | The proprietor. Needs his GitHub sign-in; the maintainer cannot and will not authenticate as him. Blocking nothing today, guarding nothing either. |
| **A1-06** | Read the first honest CI run on `9a14980`. | `gh` installed (needs a UAC approval), or the proprietor opens the Actions tab. |
| **A1-07** | GATE-24 — the whole-database cloud mirror. | **The proprietor's decision, not the foreman's.** Fixing it moves his live data. REQ-HOME-02/03 stay blocked behind it. |
| **A1-08** | The 24 unwalked affordance sites. | Each needs a per-room decision on hard vs soft delete and cascade semantics. Not a defect queue; a design queue. |
| **A1-09** | The static gate owed by the "paperwork drifted from reality" red plum. | After A1-01 returns. The gate it asks for is the same shape as the one under audit; writing it before the audit would be writing it blind. |

---

## Pomodoro cycle — this round

| # | Block | Who | Work |
| --- | --- | --- | --- |
| 1 | 25 min | Falcon One | Paste WO-003 to the contributor. While it runs: nothing. This is a rest block, and rest blocks are load-bearing. |
| — | 5 min | — | Break. |
| 2 | 25 min | Foreman | Score the return against the five rubric lines. Fact-check every finding against the repository, not against the report. |
| — | 5 min | — | Break. |
| 3 | 25 min | Foreman | Apply whichever findings survive. Commit. Do NOT push unreviewed if the finding touches the gate again — that is how A1-01 was created. |
| — | 5 min | — | Break. |
| 4 | 25 min | Both | Decide A1-02 through A1-04 — which, if any, becomes the next DO NOW. |

Four blocks, two hours with breaks. If the contributor's budget dies
mid-order, blocks 2-4 still run on whatever came back; a partial report
is evidence too.
