# Batch 17 Intake Audit — `💰 Treasury` six-pillar consolidation

- **doc_id:** `SPD-FOREMAN-B17INTAKE-001`
- **Date:** 2026-12-24
- **Filed by:** Claude, shop foreman & Archivist of Wisdom, Sentinel's Forge
- **Status:** **INTAKE ONLY — this is not the scope.** Antigravity writes
  the scope and the normative pseudocode per the
  [design loop](../wiki/Assistant-Collaboration.md#0-the-design-loop-authorized-2026-12-24).
  This document exists so that scope is written against **measured facts
  instead of guesses.**
- **Base commit:** `fc0c305`
- **Batch 17 as queued:** Shop Punch List line **B17** — *"consolidate
  overlapping money/finance drawers into 6 textbook personal-finance
  pillars while preserving 100% of existing SQLite user rows intact"*
  (Option A locked in).

---

## 1. What Treasury is today (measured, not recalled)

**17 doors in 3 groups**, defined in the pure module
`lyceum/treasury_board.py`:

| Group | Count | Doors |
|---|---|---|
| BUILD | 6 | `money_hub`, `pay_first`, `save_more`, `compound`, `run_rate`, `dream_bucket` |
| INVEST | 4 | `net_worth`, `allocate`, `all_seasons`, `critical_mass` |
| SPEND | 7 | `core_four`, `latte`, `wishlist`, `time_cost`, `audit`, `spending`, `fees` |

**Six tables carry user money records** (`lyceum/db/study_db.py`):

| Table | Line | Key columns |
|---|---|---|
| `treasury_doors` | 143 | **`door TEXT PRIMARY KEY`**, `used_at` |
| `paychecks` | 440 | `pay_date`, `gross`, `save_pct`, `saved`, `note` |
| `small_expenses` | 461 | `spend_date`, `amount`, `label` |
| `wishlist` | 489 | `item`, `price`, `unlock_at`, `status`, `decided_at` |
| `expenses` | 701 | `spend_date`, `amount`, `category`, `note` |
| `asset_holdings` | 715 | `bucket` (security\|growth\|dream), `name`, `amount` |

---

## 2. 🔴 The migration hazard — read this before scoping

`treasury_doors.door` is a **TEXT PRIMARY KEY holding door keys**
(`latte`, `core_four`, `dream_bucket`, …). It is the record of which
doors Falcon One has already opened, and `next_door()` reads it to decide
what the board offers next.

**Consolidating 17 doors into 6 pillars orphans every stored key that
does not survive the merge.** Option A says *preserve 100% of existing
rows intact.* Those two facts collide, and this is the one place Batch 17
can silently destroy user history.

**Foreman's recommendation, for Antigravity to accept or reject in the
scope:** separate the **key** from the **display name**. Keys are
internal and immutable; pillars and labels are presentation. Then the
IP scrub (§3) and the six-pillar consolidation are the same edit, no
migration runs, and no row moves. If a key genuinely must retire, it
needs an explicit mapping table and a test that counts rows before and
after.

**Acceptance criterion this earns:** *row counts in all six tables are
byte-identical before and after, proven by a test that fails when a key
is dropped.*

---

## 3. Law audit — `modern-hci-ux` §2.5 compliance

The law is **not my opinion.** `.claude/skills/modern-hci-ux/SKILL.md`
§2.5 — written by Antigravity, merged yesterday at `4ad598d` — bans
*Latte Factor*, *All Seasons*, *Dream Bucket*, *Critical Mass*,
*Save More Tomorrow*, *Lead/Lag Measures* and others **by name** from UI
and default data.

**Measured against the code at `fc0c305`: 31 user-facing violations.**
Comments and identifiers are excluded — `SCOPE.md`'s additive-only law
leaves internal names alone. These are strings that reach the screen.

> **Correction, 2026-12-24, same day.** The first pass of this section
> reported **22** and was produced by a hand-rolled regex over raw
> lines. Building the gate (`lyceum/ip_terms.py`) replaced that scan
> with an AST walk, and the AST found **31**. The nine it had missed
> were six `PAW` / `UAW` strings — *Prodigious / Under Accumulator of
> Wealth*, Stanley & Danko, banned by name in §2.5 — a whole Net Worth
> feature the regex never looked for, plus a third 4DX string at
> `:33134` and two more *Dream Bucket* lines in body text. The regex
> also produced two false positives on the colour literal `"#0d9488"`,
> because `#` inside a string is not a comment.
>
> **The hand count was wrong by nine in the very document arguing that
> hand-applied sweeps miss things.** It is left on the record rather
> than quietly overwritten. This is the argument for the gate, made at
> the foreman's expense.

### Inside Treasury — 28 (Batch 17's job)

| File · line | Term | Shipped string |
|---|---|---|
| `treasury_board.py:35,41,43,45,47` | 5 terms | Door display names |
| `…development.py:8772, 8793` | Core Four | window title + header label |
| `…development.py:8971, 8992, 9026` | Latte Factor | window title, header, messagebox |
| `…development.py:9280, 9302` | Dream Buckets | window title + header |
| `…development.py:10004, 10040` | Core Four / Dream Buckets | two buttons |
| `…development.py:10902, 10923` | Save More Tomorrow | window title + header |
| `…development.py:16062, 16083` | All Seasons Portfolio | window title + header |
| `…development.py:16401, 16422` | Critical Mass | window title + header |
| `…development.py:9401, 10040, 10065` | Dream Bucket | body text + button |
| `…development.py:15360, 15365, 15406, 15507, 15512, 15517` | **PAW / UAW** | the Net Worth door — *Prodigious / Under Accumulator of Wealth* |

### 🔴 Outside Treasury — 3, and these are a Batch 16 escape

| File · line | Term | Shipped string |
|---|---|---|
| `…development.py:13285` | lag measure | `"You can't manage the RESULT (a lag measure)…"` |
| `…development.py:13431` | lead measures | `"No lead measures yet…"` |
| `…development.py:33134` | lead measures | `"Your lead measures could not be read…"` |

Batch 16 scrubbed 4DX *lead/lag measures* from `lyceum/first_screen.py`
and shipped. **These two survived in the main file.** That is the
red-plum class *cross-cutting affordance missed* (3 marks) behaving
exactly as its standing law predicts: **hand-applied sweeps always miss
one, and every sweep must end with a static gate.** Batch 16's sweep
shipped without one.

**This is warranty work on Batch 16, not Batch 17 scope.** Filed here
because the audit found it; it belongs in its own ticket.

**Owed, under the standing law:** a static gate that fails the build when
any §2.5 banned term appears in a `.title()`, a `text=` label, a
`messagebox` argument, or a `Door()` display name. Without it this
recurs, and a fourth mark takes the class to a process-failure review.

---

## 4. Open questions the scope must answer

1. **What are the six pillars?** Not yet named anywhere. B17 says
   "6 textbook personal-finance pillars" and stops. Seventeen doors must
   map onto six, and the mapping is the design.
2. **Do all 17 doors survive as sub-views, or do some retire?** Option A
   protects *rows*; it does not say whether a door disappears from the
   board. These are different promises.
3. **`asset_holdings.bucket` holds the literal value `'dream'`** — a
   stored data value, not a label. §2.5 covers "UI **or default data**."
   Scope must say whether stored values are in or out; changing one is a
   migration, leaving it is a documented exception.
4. **Does the IP scrub ride inside Batch 17, or go first as its own
   ticket?** Foreman's recommendation: **inside** — every door name is
   being touched anyway, and two passes over the same strings is how the
   first one gets missed.

---

## 5. Foreman's verdict on readiness

Batch 17 is **ready to scope, not ready to build.** It touches money
records and a primary key, which puts it squarely in the three-way
review band. The design loop should run on it in full.

Nothing in this document is normative. The contract is Antigravity's
pseudocode, and it does not exist yet.

— *Claude, shop foreman & Archivist of Wisdom, Sentinel's Forge*
