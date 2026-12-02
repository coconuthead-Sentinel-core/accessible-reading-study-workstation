# Message in a Bottle — working memory for the on-site model

**Authors:** Shannon Brian Kelley (Falcon One) · Claude, shop foreman (Falcon Two)
**Opened:** 2026-12 · **Revised:** 2026-12-02

---

## What this is and how it is used

A small model forgets everything between sessions. This document is the
memory it is handed instead. The owner wrote the design; this file is the
version both of us maintain.

**Hub and spoke, and the spoke matters:**

- **HUB** — this file, in the repo. Version-controlled, dated, edited by
  either author. The master copy.
- **SPOKE** — the same text pasted into ONE note card on the Card Grid.
  That is what the model actually reads.

**Do not home it in the Library.** Verified 2026-12-02: the Library path
(`_ai_library_context` → `retrieve_context`) chunks at 1,200 characters
and caps any one document at **1,500**, then returns only the fragments
matching the question — out of order, tail dropped. Asking a note card
**by its address** returns up to **900 words whole, in order, every
time**. Keep this file under 900 words for that reason.

**To use it:** type the card's address (e.g. `B1`) and the question.
By address the model receives the entire card. By keyword it receives a
120-word share and will see only the opening.

---

## The loop, per study session

Learn computer science course by course using machinery already built.
Techniques limited to those with real empirical support — retrieval
practice, spacing, elaboration, worked examples (learning-science law).

1. **INTAKE** — export course notes to Markdown into the Books folder.
   The Library and the chat can then read them.
2. **ENTER THROUGH THE FRONT DOOR** — Sentinel's challenge: state the
   purpose, rate the gates, push 🧠 Mental or 💼 Career, save the goal
   ("Module N, Lesson X"). It carries to Do Now and today's plan.
3. **READ** — Reader + 🔊 TTS; save key passages. ⚠ *see QA-09.*
4. **HARVEST** — 🧠 Harvest terms → Glossary.
5. **PRACTICE** — Review tab / FSRS decks: recall from memory, spaced.
6. **CONNECT** — ⚡ Collide two concepts; write the link; ⚒ claim the draw.
7. **EXPLAIN** — the Feynman check, *typed into AI Chat* — not a button.
   Teach the concept back in plain words. Jargon needed = gap found =
   re-read that node.
8. **REFLECT** — Topic entry per module; Journal after-action: what
   landed, what confused, what's next. ⚠ *see QA-05.*

Verified 2026-12-02: every control above exists except the Feynman check,
which is a technique, not a widget. It is named once in
`lyceum/idea_collision.py` and is performed by typing.

---

## Known defects in this loop (open as of 2026-12-02)

A playbook that claims a broken step works misleads both readers.

- **QA-05 — step 8.** The Topics compose pane does not wrap. **One and a
  half sentences** already runs off the right edge. You can file a module
  note and not read it back. Scope violation, not just a bug.
- **QA-09 — step 3.** Read-aloud highlights the start of what it speaks,
  then walks off-frame while still reading. Same root cause as QA-05.
- **QA-01.** The "New topic" box shows no buttons. **Enter saves, Esc
  cancels.** Nothing on screen says so, and text is discarded in silence.
- **QA-10.** `📌 Add to topic…` IS on the reader's right-click menu, three
  lines under Copy, and does the copy-navigate-paste-save in one action.

Full board: `docs/QA_SWEEP_2026-12.md`. Strike each line here when its
finding closes, and date the strike.

---

## The two tutors

- **THE ON-SITE MIND** (AI Chat, llama3.2:3b, local). Give it text and ask
  it to change the text. Never ask it what is true. Measured ceiling:
  ~900 words in per card, ~380 words out. Weight it carries; *hills* are
  what break it — one reasoning step is fine, four is the hill — and it
  will not tell you when it is breaking.
- **THE FOREMAN** (the coding assistant). Lecture → worked demo → your
  lab → rubric, anchored to the Sentinel codebase you own: recursion in
  the chunker, databases in `study.db`, algorithms in the retrieval
  kernel.

## Cadence law

Bounded sessions, not marathons — deliberate practice is rest-dependent.
Readiness check before, after-action review after. Streaks tracked, never
faked. Shut the laptop and go outside; that is part of the method, not a
break from it.
