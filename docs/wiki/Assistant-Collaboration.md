# Assistant Collaboration

GitHub `main` is the shared source of truth. Each assistant can start
from the [README](../../README.md), [AGENTS.md](../../AGENTS.md), and
[engineering index](Engineering-Index.md).

Five assistants have shipped into this repository: **Antigravity**
(Google), **Codex** (OpenAI), **Grok** (xAI), **Copilot** (GitHub, merged
PR #57 on 2026-12-15), and **Claude**. Falcon One is the maintainer and
the only decision-maker.

---

## 0. The design loop (authorized 2026-12-24)

Ordered by Falcon One for batches that earn it. The rule it extends is
already law: `scope-first` (no code without a scope statement) and
`classroom-code` (pseudocode before code). This adds *independent review
of the design, before any code exists.*

### Order of artifacts — do not reorder

1. **Scope** — in-scope, out-of-scope, acceptance criteria.
2. **Pseudocode** — **this is the contract.** It is the only normative
   artifact.
3. **Diagram and mock dashboard** — two *views* of the contract, built
   in parallel. Both are stamped **NON-NORMATIVE** at the top.

A diagram cannot express a precondition, a decline path, or what is
discarded on an unsaved form — which is what most of this shop's punch
list is made of. **Never draw before the contract exists.** If a view
and the pseudocode disagree, the pseudocode wins and the view is redrawn.

### Who does what, and why

Each artifact is read by someone who did not write it. Writing a thing
and reviewing a thing are the same author's blind spot.

| Step | Assistant | Output |
|---|---|---|
| 1 | Antigravity | Scope + pseudocode + diagram → pushes branch |
| 2 | Codex | Audits the contract. Assigned question: **where does this fail?** Name the input, the window state, the DPI setting |
| 3 | Claude | Audits against the laws (AGENTS.md rules, the five skills, the red-plum board) + builds the mock → pushes |
| 4 | Grok | Second opinion on whichever piece is riskiest, when called |
| 5 | **Falcon One** | **Clicks the mock. ✅ / ❌. Writes the decision line.** |
| 6 | — | *Then* code, through `/sentinel-sprint` |

**Do not ask the reviewers whether they agree.** Three assistants asked
"do you agree?" will agree, and you get a warm consensus with three
signatures and no stress test — worse than one assistant's design,
because it arrives pre-blessed. Each reviewer answers a *different*
assigned question. Three different questions produce three answers;
three identical questions produce an echo.

### When to run it

**Three-way review** — shared seams, anything touching data integrity or
money rows, anything in a 🔴 red-plum class, anything bound for the
Store listing.

**One assistant and a gate** — label changes, wording, single-widget
fixes. Running the full loop on every ticket is the thing that would
collapse it.

### The work-order template

Every batch work order under `docs/work-orders/` carries these blocks.
The last two are what the loop adds:

```markdown
# Work Order — Batch NN (`Qxx`–`Qyy`): <title>
- Timestamp / Branch / Authorization

## Scope Statement (scope-first)
### In Scope
### Out of Scope (queued to Batch NN+1 — do not mix in)

## Pseudocode — NORMATIVE CONTRACT
## Diagram — NON-NORMATIVE VIEW
## Mock dashboard — NON-NORMATIVE VIEW  (link)

## Review block
### Codex — where does this fail?
  <findings>                        — signed, dated
### Claude — which law does this break?
  <findings>                        — signed, dated
### Grok — second opinion (if called)
  <findings>                        — signed, dated

## Falcon One decision
  APPROVED / REVISE / REJECTED — <date>, <one line of reasoning>
```

The **decision line is mandatory.** Three coworkers with no tiebreaker
is a hung jury; the loop has to terminate somewhere, and that is Falcon
One.

### The mock dashboard

Claude builds it as a browser artifact. It is the only one of the three
artifacts **Falcon One's own hands can prove wrong** — pseudocode and a
diagram can both be confidently incorrect right up until the real
screen, and this repository has three separate AGENTS.md rules saying so
(10, 12, 13). Aim it at the classes that keep costing: clipping,
invisible state, scroll with no affordance, silent discard. Two minutes
of clicking, not a walkthrough.

---

## 1. Assign a change

- The maintainer, Codex or Claude, gives Antigravity one task with the base
  commit, scope, acceptance checks, and relevant blueprint or defect ID.
- Antigravity opens its local checkout, fetches `origin`, and starts from
  the current `origin/main` on an `antigravity/<assignment>` branch.
  Use the [Sentinel Change Record skill](../../.claude/skills/sentinel-change-record/SKILL.md)
  to file design and verification evidence.
- All test runs use isolated data. The
  [installed workspace](Development-Workflow.md#1-the-four-stations-and-the-golden-rule)
  is the deployment copy.

## 2. Return the work

1. Antigravity pushes its assignment branch to `origin` and returns the
   branch name, commit, diff summary, and exact test commands with results.
   Include any validation still pending.
2. The maintainer opens or reviews a draft pull request against `main`,
   checks the scope and diff, and reruns the necessary tests. For UI
   changes, verify the actual Windows workflow. Record requested revisions
   in the same assignment and review the updated commit.
3. When review and acceptance are complete, the maintainer integrates the
   change and verifies the four release stations. Refresh Antigravity's
   checkout from `main` before the next assignment.

The local Antigravity checkout uses the laptop's configured Git sign-in.
The branch name and pull request identify the assignment for review.

## 3. Branch prefixes in use

| Prefix | Assistant |
|---|---|
| `antigravity/<assignment>` | Antigravity |
| `codex/<assignment>` | Codex |
| `copilot/<assignment>` | GitHub Copilot coding agent |

A checkout that has not fetched is the most common source of a false
report. `git fetch origin --prune` before describing any station, and
describe it by its **branches** (`git branch -v`), not `git status` —
a clean working tree can still hide two commits on a branch nobody
mentioned.
