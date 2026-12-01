# QA Sweep — full dashboard walk, December 2026

**Tester:** Falcon One (owner, architect/QA) · **Scribe:** Falcon Two
**Opened:** 2026-12-01 · **Status:** IN PROGRESS

---

## How this sweep is run (and why)

**Findings are logged. Nothing is fixed until the sweep closes.**

Fixing mid-sweep changes the system under test. A defect found on Tuesday
was found on a build that no longer exists by Thursday, and the sweep can
no longer say what it tested. This is the rule the owner stated himself
when he opened the sweep, and it is the correct one.

**The one exception** is a true blocker — a defect that makes further
testing impossible, not merely annoying. A blocker is fixed, the fix is
recorded here, and **the affected area is re-tested from the top.**

**Build under test:** `8f60879` — the build running on the owner's laptop.

> ⚠️ **The foreman already broke this rule once.** `b24d9d3` (compose-pane
> hint clipping) was committed on 2026-12-01 while the sweep was open. The
> owner has NOT restarted, so his screen still shows `8f60879`. He should
> not restart until the sweep closes, or findings will span two programs.
> QA-02 below was found on the pre-fix build and stays as written.

---

## Findings

### QA-01 · Topics · `_prompt_inline` discards input with no warning
**Severity: HIGH — silent data loss**
**Found:** 2026-12-01, by screenshot, during new-topic creation.

The "New topic" box shows a label and an empty field. Nothing else. Its
contract — ENTER commits, ESC cancels, the floating toolbar's yellow Save
also commits — exists only in the Python docstring at
`sentinel_personal_development.py::_prompt_inline`. The user is never told.

**Evidence of real loss.** The owner typed `Paying rent on time`, found no
button, and closed the window. The live database has no such topic. The
text is gone and nothing ever said so.

**Evidence the contract is undiscoverable.** He maximised the dialog to
full screen hunting for the buttons — a 1911x911 window holding one text
field. A user does not do that when the interface has told them anything.

**Class:** worse than the "silent decline" in shop law 3. A decline at
least speaks. This discards and stays quiet.

**Candidate fix (NOT applied):** one muted line under the field —
"Enter saves - Esc cancels" — and make it the first thing in the box, per
the lesson of `b24d9d3`: the front of a label survives every width.

---

### QA-02 · Topics · compose-pane text not saved, instruction clipped
**Severity: MEDIUM — root cause already fixed, NOT yet verified by owner**
**Found:** 2026-12-01.

Both live topics hold **0 entries** though the owner typed into the
compose pane twice. The hint that names the correct Save control reads
"... - Save (toolbar) keeps it" and clipped at "- Save (to" on his pane
width, removing the only instruction that answered his actual question.

Fixed in `b24d9d3` (Save instruction moved to the FRONT of the line; the
label now wraps to measured width). **Unverified in the field** — the
owner has not restarted and must not until this sweep closes.

---

### QA-03 · Toolbar · labels wider than their controls
**Severity: LOW — cosmetic, but a family, not a one-off**
**Found:** 2026-12-01, same screenshots.

- microphone button renders `Voice not` — too narrow for "Voice note"
- voice picker overflows into the `Normal` control beside it on long SAPI
  names, e.g. "Windows: Microsoft David Desktop"

Three instances of one family counting QA-02. A sweep, not three patches.
Deferred to the owner as architect.

---

### QA-04 · OBSERVATION ONLY — doubled phrases in typed topic names
**Severity: UNCONFIRMED — do not fix, do not assume**
**Found:** 2026-12-01.

Two names carry a doubled phrase: `Testing topic names Topic names, names
and new task` and, in the dialog, `Topic name Paying rent on time`. The
label above the field reads "Topic name:".

Most likely the owner's dictation capturing the prompt label as he reads
it aloud — i.e. **not a code defect.** Cannot be told apart from a real
echo by screenshot. **To settle it:** type a name with the keyboard only
and see whether the doubling survives. Until then this is an observation
and nothing is changed on the strength of it.

---

## Areas still to walk

- [ ] Study Notes
- [ ] AI Chat
- [x] Topics — QA-01 … QA-04
- [ ] Glossary
- [ ] Commentary
- [ ] Journal
- [ ] Matrix
- [ ] Planner
- [ ] Card Grid
- [ ] Open / Library / Prompts
- [ ] Review
- [ ] Floating toolbar (Add / Save / Delete, Tour, Undock)

## When the sweep closes

1. Fix in one batch, severity order: HIGH, then MEDIUM, then the LOW family.
2. A guard test per defect, per shop law — a fix with no gate drifts back.
3. **Re-sweep the areas that were fixed.** A fix is a new build.
4. Record the closing build hash here.
