# Message in a Bottle — working memory for the on-site model

**Authors:** Shannon Brian Kelley (Falcon One) · Claude, shop foreman (Falcon Two)
**Opened:** 2026-12 · **Revised:** 2026-12-02

A small model forgets everything between sessions. This is the memory it
is handed instead.

- **HUB** — this file, in the repo. Version-controlled. The master copy.
- **SPOKE** — the same text in ONE note card. That is what the model reads.

**Not the Library.** Verified 2026-12-02: the Library path chunks at 1,200
characters, caps one document at 1,500, and returns only fragments that
match the question — out of order, tail dropped. A card asked **by its
address** returns up to 900 words whole. **Keep this file under 900 words
or its ending silently stops reaching the model.** (It crossed that line
once, on 2026-12-02, and had to be trimmed back.)

**Use:** type the address plus the question — `B1, what is step 4?`
By address the model gets the whole card; by keyword, only the opening.

---

## THE ONE RULE — never ask it to summarise this document

Earned by test, 2026-12-02. Asked to tutor from this playbook, the model
restated it competently and inserted a fabrication:

> "Reviewing FSRS decks **(Feynman Style Questions)**"

FSRS is the **Free Spaced Repetition Scheduler** (`lyceum/srs.py`). It met
an unknown acronym, found "Feynman" two lines below, and manufactured an
expansion from the nearest word. It also glossed "the gates" as "your
focus" — they are seven life areas — and ran out mid-sentence at 512
tokens.

**This document is its memory.** A trusted paraphrase puts the fabrication
INTO the memory, where it teaches the next session something false in the
owner's own handwriting.

**So: ask it to ACT on the bottle, never to restate it.** Reading is
retrieval. Restating is generation, and generation is where it invents.

---

## The loop, per study session

Techniques limited to those with real empirical support — retrieval
practice, spacing, elaboration, worked examples.

1. **INTAKE** — course notes to Markdown into the Books folder.
2. **ENTER THROUGH THE FRONT DOOR** — state the purpose, rate the gates,
   push 🧠 Mental or 💼 Career, save the goal ("Module N, Lesson X"). It
   carries to Do Now and today's plan.
3. **READ** — Reader + 🔊 TTS; save key passages. ⚠ *QA-09.*
4. **HARVEST** — 🧠 Harvest terms → Glossary.
5. **PRACTICE** — Review tab / FSRS decks: recall from memory, spaced.
6. **CONNECT** — ⚡ Collide two concepts; write the link; ⚒ claim the draw.
7. **EXPLAIN** — the Feynman check, *typed into AI Chat, not a button.*
   Teach it back in plain words. Jargon needed = gap found = re-read.
8. **REFLECT** — Topic entry per module; Journal after-action. ⚠ *QA-05.*

Verified 2026-12-02: every control above exists except the Feynman check,
which is a technique, named once in `lyceum/idea_collision.py`.

## Open defects in this loop (2026-12-02)

- **QA-05 / step 8** — Topics pane does not wrap. **A sentence and a half**
  runs off the edge. You can file a note and not read it back.
- **QA-09 / step 3** — read-aloud walks off-frame mid-sentence. Same root.
- **QA-01** — the New topic box shows no buttons. **Enter saves, Esc
  cancels.** Nothing says so; text is discarded in silence.
- **QA-10** — `📌 Add to topic…` IS on the reader's right-click menu, three
  lines under Copy, and replaces copy-navigate-paste-save.

Board: `docs/QA_SWEEP_2026-12.md`. Strike and date each line as it closes.

## The two tutors

- **ON-SITE MIND** (AI Chat, llama3.2:3b, local). Give it text, ask it to
  change the text. Never ask what is true. ~900 words in, ~380 out.
  Weight it carries; **hills** break it — one reasoning step is fine, four
  is the hill — and it will not tell you when it is breaking.
- **THE FOREMAN** (coding assistant). Lecture → demo → your lab → rubric,
  anchored to the codebase you own: recursion in the chunker, databases in
  `study.db`, algorithms in the retrieval kernel.

## Cadence law

Bounded sessions, not marathons — deliberate practice is rest-dependent.
Readiness check before, after-action review after. Streaks tracked, never
faked. Shut the laptop and go outside; that is part of the method.
