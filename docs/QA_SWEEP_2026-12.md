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

**Build under test:** `b24d9d3` **as of 2026-12-02** (was `8f60879`).
The owner restarted Sentinel, which the board had asked him not to do
mid-sweep. Recorded rather than scolded: the restart produced a FIELD
VERIFICATION that no amount of local testing could, and the deviation
is logged in the completion report §7.4.2. Findings QA-01 and QA-03
…QA-13 were raised on `8f60879`; every one of them has been re-seen
or is unaffected, except where noted per finding. — the build running on the owner's laptop.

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
**Severity: MEDIUM — ✅ CLOSED 2026-12-02, VERIFIED IN THE FIELD**
**Found:** 2026-12-01.

Both live topics hold **0 entries** though the owner typed into the
compose pane twice. The hint that names the correct Save control reads
"... - Save (toolbar) keeps it" and clipped at "- Save (to" on his pane
width, removing the only instruction that answered his actual question.

Fixed in `b24d9d3` (Save instruction moved to the FRONT of the line; the
label now wraps to measured width).

**✅ VERIFIED CLOSED 2026-12-02.** The owner restarted and screenshotted
the running app. The hint now reads "💾 Save (toolbar) keeps what you
type below · right-click to paste · slide the bottom bar to bring a long
line into view · A− / A+ resize" and **wraps onto two lines** at his real
pane width. Nothing is clipped. First finding on this board closed by
field evidence rather than by a passing test.

**And the same screenshot re-confirmed QA-05 as OPEN** on the new build:
the compose pane below still reads "When I turned twenty-five, I had been
working for six years, s(" with the remainder off the right edge. One
frame, one fix verified and one defect re-confirmed.

---

### QA-03 · Toolbar · labels wider than their controls
> **FIXED — Block 8, 2026-12-03.** The mic button was created saying
> `🎤  Voice` and restored to `🎤  Voice note`: one state, two
> spellings. Both sites now share `MIC_IDLE` and the button is sized
> from every state it can show. The voice picker is sized from the
> voices installed rather than a guessed 12.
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

### QA-05 · Topics · the compose pane is the only one in the app that does not wrap
**Severity: HIGH — ESCALATED TWICE on 2026-12-01. It blocks the app's
own designed workflow, and it breaks a BINDING scope requirement
(SCOPE.md §1, neurodivergent-first laws). See QA-09.**

> **Measured ceiling, from the owner:** it is not long paragraphs
> that overflow. **One and a half sentences** already runs off the
> right edge at his window size. Whatever was assumed about this
> pane's capacity, that is the real number.
**Found:** 2026-12-01, by the owner, from a screenshot. His find, not the
foreman's; the foreman was looking at the dialog above it and missed this.

The Topics read/write pane is built with `wrap=tk.NONE`. A long line runs
off the right edge and is reachable only by dragging a horizontal slider.
Reopen the entry weeks later and the view sits wherever it was left, so
what he sees is the middle of his own sentence:

    at you can use to write yourself a personal note for a new task

The opening words are off-screen to the LEFT. He wrote it; he cannot read
it.

**The count settles whether this is design or drift.** One pane in the
shell uses `wrap=tk.NONE`. Thirty-three use `wrap=tk.WORD`. The app's own
convention is to wrap, and this pane is the lone exception.

**How it survived a previous pass.** The comment at line ~3303 reads:
"keep its wrap=NONE, since its bottom horizontal slider is how the user
brings long lines into view." That has the causality backwards. The
slider is not a feature the wrap setting protects; the slider exists
BECAUSE the pane does not wrap. A workaround was mistaken for the design
and then defended in a comment, which is how it got through the A-/A+
fix that touched these same lines.

**And A-/A+ cannot rescue it.** A smaller font fits more characters per
line but never introduces a line break, so a sufficiently long note is
unreadable at EVERY font size. The owner pressed A- expecting the text to
fit and was right to expect it.

**Candidate fix (NOT applied):** `wrap=tk.WORD`, drop the horizontal
scrollbar that only existed to serve the defect, and keep the A-/A+ font
scaling that already works. Then re-read an existing long entry to
confirm old rows reflow rather than needing migration.

**For the blueprint index when the sweep closes:** "horizontal scrolling
for prose" is not recorded as a trap anywhere. It is one. Prose wraps;
code and tables scroll. The owner's memory ("6 months later, we had a
similar problem") was the only record this had bitten before.

---

### QA-06 · Topics · there is no subtopic, though the owner believes there is
**Severity: MEDIUM — model mismatch, not a crash**
**Found:** 2026-12-01.

The owner described the list as "the main topic and a subtopic". The
table has no parent:

    CREATE TABLE topics (
        id INTEGER PRIMARY KEY,
        title TEXT NOT NULL UNIQUE,
        created_at TEXT NOT NULL
    )

The two rows are siblings. Nothing in the schema, the list widget or the
entries pane expresses containment.

This matters more than a cosmetic defect because he is about to build a
FILING HABIT on a hierarchy that does not exist — and filing habits are
expensive to undo once there are hundreds of rows. Either the app grows
a parent (additive migration, `parent_id INTEGER NULL`, indent in the
list) or the owner knows it is flat and names topics accordingly.

Architect's call. Nothing changes until he rules.

### QA-07 · Topics · nested scrolling — four vertical bars, three stacked in one column
> **PARTLY FIXED — Block 8, 2026-12-03.** The compose pane's dead
> horizontal bar is removed with QA-15's two siblings, so this
> finding is one bar smaller than filed. **The outer canvas is still
> open and still blocked:** deciding whether it can go needs a
> measurement in the running app, not a code read.
**Severity: MEDIUM — structural, and it makes the wheel unpredictable**
**Found:** 2026-12-01, by the owner, from a zoomed crop of the right edge.
He could not name it and asked the right question anyway: "what happens
if you remove the two small sliding bars and shorten the longer bar?"

The tab wraps its whole content in a scrolling `tk.Canvas`
(`panel_scrollbar`) and then gives three children their own vertical
scrollbars inside it — the topics list (`tsb`), the entries list (`sb`),
and the compose pane (`cvbar`, plus `chbar` horizontally). Four vertical
bars on one tab, three of them inside a ~40px column at the right edge.

**The visible stacking is the symptom; nested scrolling is the defect.**
A scroll region containing scroll regions on the SAME axis leaves the
mouse wheel with no unambiguous target — which pane it drives depends on
where the pointer happens to sit. The owner felt this before he had
words for it.

**Costing his proposal, because it is cheaper than it looks:**

- `chbar` (horizontal) — **free.** It exists only to serve QA-05's
  `wrap=tk.NONE`. Turn wrapping on and it has nothing to scroll.
- outer canvas — real work. Removing it means the tab stops being a
  scrolling page and the panes take the height directly. This is the
  "shorten the long bar to meet the left one" idea, correctly stated.
- `tsb` and `sb` — **keep.** Honest bars over genuinely overflowing
  lists. Deleting a scrollbar does not delete the overflow; it hides
  the handle and strands the content.

**The test that settles whether the outer canvas earns its place:** at
his real window size, does the tab's content exceed the viewport? If the
scrollregion equals the viewport the bar is inert and the canvas is pure
cost. From the screenshot the thumb nearly fills its track, which
suggests very little range — but a screenshot is not a measurement and
this must be checked in the running app before the canvas is removed.

**Discipline note.** This is Human-Computer Interaction, a standard
knowledge area in the ACM/IEEE computing curricula and in SWEBOK — the
owner asked whether it counts as classroom computer science and it does.
No named "law" is cited here because none was verified; nested-scroll
avoidance is well-established practice, and dressing it in a fake
citation would be worse than stating it plainly.

### QA-08 · Reader · the one-click path to Topics is in the menu and was not seen
> **FIXED — Block 8, 2026-12-03.** The item is added unconditionally,
> which settles the board's open question: this is density, not a
> hiding condition. It was item 31 of 33. The three
> send-the-selection-somewhere actions now open the menu, above the
> clipboard verbs.
**Severity: LOW-MEDIUM — discoverability, and it left the real feature untested**
**Found:** 2026-12-01, from the owner's own account of how he filed a
book paragraph.

He did it the long way, and it worked: open the book, scroll to the
chapter, select a paragraph, right-click Copy, navigate to Topics, click
the pane, right-click Paste, press Save. Seven steps, correct result,
and the entry is in the database.

The reader's right-click menu he opened to reach Copy already contains,
three lines down:

    🖍  Highlight selection
    📌  Add to topic…
    📝  Add to Study Notes

`add_selection_to_topic` does steps 4-7 in one action — pick or create
the topic, text copied in, reader keeps its copy. He opened the menu
holding it and did not see it. That is a statement about the menu, not
about him.

**The consequence matters more than the convenience.** He has now proven
the MANUAL WORKAROUND works. The built-in path — the one the feature was
designed around — remains unexercised. The sweep has tested the detour
and not the road.

**Next test, written out so it can be handed in:** highlight a paragraph
in the reader, right-click, 📌 Add to topic…, choose `Personal
Development Library test`, and confirm the count moves (1) -> (2) and
the new entry holds the right text.

**Why QA-05 was escalated today.** This workflow IS the design: book ->
paragraph -> topic. A book paragraph is precisely the content a
`wrap=tk.NONE` pane cannot display. The feature and the defect are in
direct conflict, so the wrap setting does not merely inconvenience a
long line — it defeats the use case the Topics tab exists to serve. The
owner reached that conclusion himself and stated it plainly: turn wrap
on and you can save a whole paragraph and read it.

### QA-09 · Topics · read-aloud walks off the frame while it is still speaking
**Severity: HIGH — defeats the accommodation the app is built around**
**Found:** 2026-12-01, by the owner: "even whenever you click on the read
button and it reads it for you, it's still out of frame."

Confirmed in code. The floating toolbar's 🔊 Read highlights the spoken
range and calls:

    target.tag_add("ftb_reading", start_idx, end_idx)
    target.see(start_idx)

`.see()` brings the START of the spoken range into view. In a
`wrap=tk.NONE` pane the rest of the line continues past the right edge,
so the highlight advances off-screen while the voice keeps reading. The
user hears words they cannot see.

`_ftb_read_toggle` reads "the widget the user was last typing or
dictating into", so the Topics compose pane is a legitimate target and
this is reachable in normal use, not a corner case.

**Why this outranks a layout complaint.** SCOPE.md §1 lists the
neurodivergent-first design laws as **binding requirements, not
preferences**. Read-aloud with follow-along highlighting IS the dyslexia
accommodation — the owner is the user it was written for. Text that
leaves the frame while being read does not degrade the accommodation, it
cancels it. This is therefore a scope violation and not only a defect.

**Root cause is shared with QA-05.** Fixing `wrap` fixes this: wrapped
text has no horizontal dimension to escape through, and `.see()` then
does what it was always meant to do. No separate fix is expected, but
this must be RE-TESTED on its own after the wrap change — a shared root
cause is a hypothesis until the second symptom is confirmed gone.

**Test to hand in:** paste two sentences, press 🔊 Read, and watch
whether the highlight stays visible for the whole reading.

---

### QA-10 · Reader · "📌 Add to topic…" is present and the owner cannot find it
> **FIXED — Block 8, 2026-12-03**, with QA-08 and by the same change.
> **Still owed: his confirmation.** Whether the hoisted position is
> where he looks can only be answered by him opening the menu.
**Severity: MEDIUM — discoverability, now reported twice**
**Found:** 2026-12-01. Follows QA-08 and upgrades it from an inference.

He stated, after being told where it is: "There's no way to directly
paste it into topics that I can see." The item is verified present on
`_build_text_context_menu`, the reader's own right-click menu, three
lines below the Copy he uses:

    🖍  Highlight selection
    📌  Add to topic…
    📝  Add to Study Notes

Two independent reports from the only user, one of them AFTER being told
the item exists, is no longer a guess about discoverability. Either the
item is conditionally hidden in the state he is in, or the menu is too
dense to read at a glance.

**Settle it before fixing it:** open the reader with a paragraph
selected, screenshot the right-click menu, and see whether the item is
actually drawn. If it is drawn, this is a legibility problem in the
menu. If it is not, there is a condition hiding it and that is a
different and larger defect.

### QA-05 CONTROL GROUP — established 2026-12-02, settles the argument
**This is not a new finding. It is the evidence that closes QA-05 to debate.**

Walking Study Notes produced the experiment nobody designed. Two note
panes, same application, same job — accept typed prose and show it back:

    Study Notes editor :  scrolledtext.ScrolledText(right, wrap=tk.WORD)
    Topics compose     :  tk.Text(cwrap, wrap=tk.NONE)

The owner's Study Notes entry wraps to a second line on screen and is
fully readable. His Topics entry, one and a half sentences long, is not.

QA-05 can therefore no longer be defended as a deliberate choice. The
sibling pane, written by the same hand for the same purpose, does it the
other way, and the app's wider convention agrees with the sibling (33
panes `wrap=tk.WORD`, 1 `wrap=tk.NONE`). The comment guarding the
outlier — "keep its wrap=NONE, since its bottom horizontal slider is how
the user brings long lines into view" — now stands alone against the
whole house.

---

### QA-11 · Study Notes · auto-title leaves a dangling separator
> **FIXED — Block 8, 2026-12-03.** `labels.clean_title` at save. Not
> at prefill: the stamp has to end in a separator for him to type
> after it.
**Severity: LOW — cosmetic, but it is the app not finishing its sentence**
**Found:** 2026-12-02, in the database behind his screenshot.

    title = 'Mon Nov 16, 2026 · 21:23 —'

The template appends " — " expecting a user-supplied title. When none is
typed the dash is left hanging. The app offers a slot, the owner declines
it, and the punctuation is not cleaned up. Same family as QA-03: the
interface says more than it means to.

**Candidate fix (NOT applied):** strip trailing separator characters when
the user portion is empty.

---

### QA-12 · Study Notes · two timestamps for one note, disagreeing by 46 minutes
> **FIXED — Block 8, 2026-12-03.** The stamping points are confirmed
> in code and the split is INTENTIONAL and useful: the title is the
> time he started, `created_at` the time he saved. Labelled, not
> removed — and a gate keeps the split alive.
**Severity: LOW-MEDIUM — probably correct behaviour, entirely unexplained**
**Found:** 2026-12-02.

    title      says  21:23
    created_at says  22:09:30
    updated_at says  2026-12-01T12:21:40

The likely explanation is benign: the title is stamped when **+ New** is
pressed and `created_at` when **Save** is pressed, so the gap is just how
long he spent writing. That is defensible — arguably useful, since it
records when a thought started as well as when it was filed.

**But nothing in the app says so.** A user comparing the two sees one
note claiming two different times and no account of which is which. For
a tool whose whole promise is "file it today, trust it in three weeks",
an unexplained timestamp discrepancy is corrosive out of proportion to
its size.

**Settle before fixing:** confirm the stamping points in code. If the
split is intentional, LABEL it (started / saved) rather than removing it.
If it is accidental, the title should carry the save time.

---

### Study Notes — what PASSED, recorded because a sweep that only logs failures lies
Walked 2026-12-02. Against SCOPE.md §3 ("the owner can perform each
shipped workflow on his real display"), Study Notes **passes**:

- a note was created, titled, bodied, saved, and is in `study_note_entries`
- it survived from 2026-11-16 to 2026-12-01 across sessions and reboots
- **the body wraps and is fully readable** — the thing Topics cannot do
- the archive list on the left shows the saved entry
- the owner's own verdict: "can the human use this? Yes, it can be used."

Two LOW/LOW-MEDIUM cosmetic findings against a working workflow. This is
what a healthy area looks like on this board, and it is the first one.

### QA-13 · AI Chat · the prompt score survives the text it was describing
**Severity: LOW-MEDIUM — the app stating something that stopped being true**
**Found:** 2026-12-02, in the owner's screenshot: "Prompt quality: 100/100
· Excellent — Great prompt — all the key parts are here" displayed above
an EMPTY input box.

Full mechanism confirmed in code, both ends:

    line 4724  chat_input.bind("<KeyRelease>", ... _ai_update_coach)
    line 4916  chat_input.delete("1.0", tk.END)      # Send clears the box

`_ai_update_coach` handles empty text correctly — `if not text:
var.set("")` — and the kernel scores "" as 0. The logic is right. It is
simply never asked: the only trigger is `<KeyRelease>`, and a
PROGRAMMATIC clear fires no key event. So Send empties the box and the
score for the message he just sent stays on screen, now describing
nothing.

That `100/100` is the Study Workflow Playbook's score, still displayed
after the playbook left the box.

**Family.** This is the house signature again, inverted. Elsewhere the app
knows something and does not say it (QA-01, QA-08/10). Here it says
something it no longer knows. Both are the status line and the state
disagreeing.

**Candidate fix (NOT applied):** call `_ai_update_coach()` after the
clear at 4916, or bind to `<<Modified>>` instead of `<KeyRelease>` so
programmatic edits are seen too. The second is the real repair; the first
patches this one call site and leaves the next one to be found.

---

### AI Chat — what PASSED, live-tested
Walked 2026-12-02. The owner tested it the hard way, with real work: he
pasted the Study Workflow Playbook in, took the model's reply, and
brought both back for grading. Against SCOPE.md §3 it **passes**:

- the model loaded, answered, and identified itself honestly
  ("I am llama3.2:3b, running on your laptop")
- the greeting states its real strengths and limits, with the Wei et al.
  caveat marked as a warning rather than a measurement
- the prompt coach scored a real prompt and offered ✨ Improve
- 🌐 Web search and ☁ OneDrive toggles present; 📄 Draft present
- Clear Chat present
- the reply WRAPPED and was fully readable — unlike Topics
- the owner's verdict: "it works well enough to where it can be used"

**And the model's own failure is recorded where it belongs, not here:**
the FSRS / "Feynman Style Questions" fabrication is a MODEL limit, not a
Sentinel defect. The app delivered the text faithfully and the reply
faithfully. The rule it earned lives in `docs/MESSAGE_IN_A_BOTTLE.md`.
Keeping those separate is the point: a sweep that blames the app for the
model's mistakes cannot be trusted on the app.

### Glossary — PASS, and the cleanest area on this board
Walked 2026-12-02. The owner selected each of the three terms in turn and
screenshotted each result, rather than checking one and assuming the
rest. That is the correct method and it is worth saying so.

**Provenance, read from the live database:**

    term 'final result' · 'journal' · 'Success'
    source = '🧠 Harvested from 7_Strategies_for_Wealth___Ha00001 (1) (1).docx'
    created = 2026-12-01T11:51:04   (all three, one operation)

He did not type these. **🧠 Harvest read a .docx out of his Library,
extracted three term/definition pairs, and filed each with the document
it came from.** That is step 4 of the playbook in
`MESSAGE_IN_A_BOTTLE.md`, working end to end on real material.

**Verified passes:**

- all three terms selectable, each showing its own correct definition
- **definitions WRAP** — two lines on `journal`, three on `Success`
- **case-insensitive ordering**, `term TEXT NOT NULL COLLATE NOCASE
  UNIQUE`. Proof it is working rather than coincidence: the list renders
  `final result · journal · Success`, whereas a case-SENSITIVE ASCII sort
  would place `Success` first (S=83 < f=102). The collation is doing real
  work in the screenshot.
- **provenance recorded per term** — the strongest feature in this area.
  Three weeks on, "where did this definition come from?" is answerable
  from the row itself. Most glossaries cannot do that.
- term count accurate (3 terms, 3 rendered)

**THIRD wrap control group for QA-05.** Study Notes wraps, AI Chat wraps,
Glossary wraps. Only the Topics compose pane does not. The outlier is now
isolated against three siblings and a 33-to-1 convention count.

---

### QA-14 · Glossary · one harvested definition may not match its term
**Severity: UNCONFIRMED — do not change anything on this**
**Found:** 2026-12-02.

    'final result' → "A clear visual presentation of the tasks before you."

That does not read as a definition of "final result". The `Success` entry,
by contrast, reads as genuine Jim Rohn ("from lethargy to exercise, from
candy to fruit, from spending to investing"), so the extractor is not
simply producing noise.

**Cannot be settled from here** — the scribe does not have the source
document and will not guess at a book's contents. **The test belongs to
the owner:** open
`7_Strategies_for_Wealth___Ha00001 (1) (1).docx`, search for "final
result", and compare the passage with the harvested definition. If they
disagree, this becomes a real defect in the extraction logic and is
re-graded. If they agree, the book simply uses the phrase in an unusual
place and nothing is wrong.

**Not graded as a defect until that check is done.** An extractor accused
on a hunch is worse than one left alone.

---

### Glossary — tested gaps, recorded so the PASS is honest
Not failures. Simply not exercised, and the pass is scoped accordingly:

- **the Search box** — present in every screenshot, never typed into
- editing or deleting an existing term
- **harvest yield** — three terms from an entire book. Unknown whether
  that is the expected number or whether extraction stopped early. Worth
  one comparison run against a second document before trusting the yield.

### Commentary — PASS, and the manual authoring path proven
Walked 2026-12-02. Two screenshots: the tab on open (titles left, empty
right pane) and the same tab after selecting `John Templeton`, body
rendered with the selection highlighted in the list.

**Live row, read-only:**

    id=1  title='John Templeton'  body_chars=1645
    source=''  created=2026-12-01T12:06:16

`source` is empty. **The owner wrote this entry himself** — he did not
harvest it. Set against the Glossary, where all three terms carried a
Harvest source, both authoring paths into the study store are now proven
on real content.

**Verified passes:**

- select a title, body renders in the right pane; selection highlighted
- **the body WRAPS** — `tk.Text(carea_frame, wrap=tk.WORD, ...)`
- read-aloud over the rendered body, followed along with the scrollbar,
  exercised live by the owner
- the pane is `state=tk.DISABLED`, correct for a read surface, and Tk
  still permits select-and-copy from it — which is exactly the
  highlight → right-click → copy → paste-into-notes route he described
- entry count accurate (1 entry, 1 rendered)

**FOURTH wrap control group for QA-05.** Study Notes, AI Chat, Glossary,
Commentary. Four sibling read panes wrap. The Topics compose pane is now
the only `wrap=tk.NONE` surface in a shell of 34.

**A documented design decision, recorded as a pass rather than a
finding.** `commentaries.title` is deliberately NOT unique, unlike
`glossary.term`, and the schema comment says why: several commentaries
may share a similar title. The reasoning is written down beside the
constraint it explains. That is what the paperwork is for.

---

### QA-15 · Commentary · a horizontal scrollbar that cannot scroll
> **FIXED — Block 8, 2026-12-03.** And it was **three** bars, not
> one: Topics' compose pane and the Glossary definition pane carried
> the same dead control. A gate forbids any horizontal scrollbar in
> this shell, since every Text in it wraps.
**Severity: cosmetic — a dead control, not a broken one**
**Found:** 2026-12-02 by reading `sentinel_personal_development.py:22721`.

    self.commentary_area = tk.Text(carea_frame, wrap=tk.WORD, ...)
    chsb = tk.Scrollbar(carea_frame, orient=tk.HORIZONTAL,
                        command=self.commentary_area.xview)
    chsb.pack(side=tk.BOTTOM, fill=tk.X)      # packed unconditionally

With `wrap=tk.WORD` no line ever exceeds the pane width — Tk falls back
to character wrapping even for a single word too long to fit — so
`xview` stays pinned at 0.0–1.0 and the bar has no range to travel.
A full-width control sits at the bottom of the pane doing nothing.

**This is the same family as QA-03**, the sliding bars the owner
questioned in Topics. He was reading the screen correctly then, and this
is the second instance of the pattern found by reading the source.
`classroom-code` states it plainly: a control that does nothing is a
defect. Two instances make it a pattern worth a shell-wide check at fix
time rather than two separate patches.

**Does not block use.** Nothing about Commentary fails because of it.

---

### Commentary — tested gaps
- **the Search box** — present, never typed into. Second area running.
  Worth one deliberate search pass across Glossary and Commentary
  together when the sweep reaches its fix phase.
- Add / Save / Delete on a commentary entry — the toolbar is visible in
  both screenshots; only reading was exercised.

### Journal — PASS, and a successful consolidation found in the source
Walked 2026-12-02. Two screenshots: `2026-12-02` selected with an empty
body, then `2026-12-01` selected showing its text. The owner exercised
the full path live — green ✚ to stamp the date, paste, 💾 Save from the
floating toolbar, 🗑 Delete, and 🔊 Read.

**Live rows, read-only, matching the screenshots exactly:**

    id=2  date=2026-12-02  chars=0   body=''
    id=1  date=2026-12-01  chars=46  body='Just checking to see if this is going to work.'

**Verified passes:**

- ✚ stamps the date automatically; the owner never types it
- **newest-first ordering is real**, not a label:
  `ORDER BY entry_date DESC, id DESC` in `_refresh_tab_journal`
- **the body WRAPS** — `scrolledtext.ScrolledText(right, wrap=tk.WORD, ...)`
- **`undo=True`** is set on the journal body, so Ctrl+Z works there.
  Worth telling the owner; it is not advertised anywhere on screen.
- floating-toolbar Save, Delete and Read all reach this pane, confirmed
  live rather than inferred
- entry count accurate (2 entries, 2 rendered)

**FIFTH wrap control group for QA-05.**

**A consolidation that worked, and said so.** The Journal's own Save, 🎤
Voice and 🔊 Read buttons were deliberately removed, each replaced by a
source comment naming the reason — the floating toolbar provides them
globally now. The owner then confirmed live that the toolbar does the
job in this tab. A removal, its reason, and its replacement verified in
the field. Recorded as a pass, not a gap.

---

### A near-miss, recorded because checking it was the point
The journal body configures its read-along highlight at construction
time to a hardcoded Yellow:

    background=self.HIGHLIGHT_COLORS.get("Yellow", "#fde047")

That reads like the floating toolbar's colour picker failing to reach
this pane — and it is not. Line 5372 reconfigures the `reading` tag from
`_ftb_read_color_var` when reading actually begins, so the construction
value is only a default. Change the toolbar to green and the Journal
follows.

**No defect. Logged anyway.** A sweep that records only what it found
hides how often it looked. This is the second time on this board that
reading one line further turned a suspicion into nothing.

---

### QA-16 · Journal · the list computes a preview it cannot display
> **FIXED — Block 8, 2026-12-03.** Two causes, both closed: the
> length was a constant never checked against the pane, and the pane
> was `stretch="never"` so widening the window could not help. The
> budget is now measured from the widget's own font.
**Severity: cosmetic**
**Found:** 2026-12-02.

    preview = " ".join((body or "").split())[:36]   # computes 36 chars
    paned.add(left, minsize=200, stretch="never")   # pane renders ~20

The owner's screenshot shows `2026-12-01  Just`. The app built a
36-character preview and displayed four of them. The left pane is
`stretch="never"`, so widening the window does not help.

**Same family as QA-01, QA-08, QA-10 and QA-13** — *the app knows
something and never says it.* That is now five instances across five
areas, and it is the dominant defect class on this board.

**Does not block use.** The date is the identifier here and the date is
fully visible.

---

### Journal — observed behaviour, not graded
An entry with a zero-length body persists (`id=2`, 0 chars). That follows
from the design the owner described: ✚ stamps a date first and the body
arrives afterwards, so an empty row is a legitimate intermediate state.
Nothing prunes one that is never filled in. Recorded as behaviour so a
later reader does not mistake it for corruption.

### Priority Matrix — PASS, and the owner's screenshots beat the database
Walked 2026-12-02. Four screenshots, one per quadrant: Do Now holding
content, then Do Later, Delegate and Scheduled each empty.

**Live rows, read-only, matching the screenshots exactly:**

    do         rows=1  chars=1651
    delegate   rows=1  chars=0
    eliminate  rows=1  chars=0
    schedule   rows=1  chars=0

**Verified passes:**

- all four quadrants render with their colour coding and grid positions
- **the scoreboard is real, not decoration.** `🏆 best: 26` is computed
  live as the maximum completions in any single day:

      SELECT COALESCE(MAX(c),0) FROM (SELECT COUNT(*) AS c
      FROM matrix_task_log GROUP BY substr(completed_at,1,10))

  over **112 real log rows**. `today: 0` is honest — nothing checked off
  yet today. The gamification is backed by his own history.
- right-click → copy → paste into any quadrant, exercised live
- ✚ Add line / − Remove line / ✓ Done line all present and reachable

**An architectural fact recorded so nobody mistakes it for a gap.** Each
quadrant is ONE row — a free-text pane, not a task table. There are no
per-item records inside a quadrant; items become individual records in
`matrix_task_log` only once checked off. That is why moving work from
green to yellow is copy-and-paste rather than drag-and-drop, exactly as
the owner described it. A design decision, deliberately made. Its one
consequence: the app cannot answer "how many items are in Delegate."

---

### QA-17 · Matrix · the Do Later subtitle names the wrong quadrant
**Severity: important — textbook fidelity, one string**
**Found:** 2026-12-02 **by the owner's four screenshots.** Reading the
database could not have found this. Only seeing the four subtitles side
by side could.

`sentinel_personal_development.py:27515`

    ("do",        "🔥 Do Now",    "Urgent  &  Important",      ...)
    ("eliminate", "⏳ Do Later",  "Lower priority / can wait", ...)
    ("delegate",  "👥 Delegate",  "Urgent, Not Important",     ...)
    ("schedule",  "🗓 Scheduled", "Important, Not Urgent",     ...)

Three quadrants state their coordinate on the urgent/important grid. The
fourth does not. Its missing coordinate is **"Not Urgent, Not
Important."**

**And it is worse than merely off-pattern.** *"Can wait"* is the
definition of **Important, Not Urgent** — which is the Scheduled box,
diagonally opposite. **The subtitle on box 4 describes box 3.** A reader
checking this screen against Eisenhower or Covey finds two quadrants
claiming the same ground and one grid position unlabelled.

**This is separate from, and cleaner than, the open `eliminate` vs "Do
Later" naming decision in Assistant-Notes §5.** Whatever that box ends up
being called, its subtitle should state its grid coordinate the way the
other three do. That holds under every option on the table, so it can be
fixed without waiting for the naming decision.

**One string. No logic, no schema, no key change.**

---

### A scope correction, not a defect — the four-box fill plan
The owner's stated plan: *"You give it around 800 words. It can give you
around 200 words to put in each one of these boxes."*

200 words × 4 boxes = **800 words of output**. The measured ceiling is
**~380 words out** (`num_predict=512`, §7.4.5). The plan does not fit in
one request; the model will truncate around the second box.

**It fits as four requests** — one quadrant at a time, ~200 words each,
well inside the ceiling. Same total work, four turns instead of one. The
800-word input figure is fine; it is the output side that does not fit.

Recorded here rather than as a finding because the app is behaving
correctly. The plan needed the correction, not the code.

### Planner — PASS, the most-used surface in the app
Walked 2026-12-02. One screenshot: week of Nov 30 – Dec 06, Wed 12-02
highlighted as today, two tasks on Tue 12-01, the other six days empty.

**Live store, read-only:**

    rows=106   distinct days=47   done=52 (49%)

**106 tasks across 47 distinct days over roughly six months.** By row
count this is the most-used surface in Sentinel. Not a demo — a tool the
owner lives in. Worth stating plainly in the completion report, because
"does anyone actually use it" is the first question a stakeholder asks.

**Verified passes:**

- the rendered week matches the store exactly. Tue 12-01 holds `id=144`
  and `id=146`; no rows exist for 11-30 or 12-02, and none are drawn.
  `id=145` carries day `2026-11-29`, outside this week, and correctly
  does not appear.
- today's column highlighted on the correct date
- Prev / Today / Next present
- ☐ checkboxes render per task; 52 of 106 are checked in the store
- **task text WRAPS** — six lines on `id=144` in the screenshot.
  **SIXTH wrap control group for QA-05.**

---

### ✅ QA-04 CLOSED 2026-12-02 — the doubling is field overlap, not code
The open question was whether the doubled phrases in goal-linked rows
were dictation capture or a code echo. **It is neither.** The planner
stores goal-linked tasks as `🎯 {goal title}: {step}`:

    id=144  '🎯 Keep the home where it sits — written plan on the lot
             rent: Ask the landlord for a written payment plan on the
             lot rent'
             └───── goal title ─────┘  └───── step text ─────┘

The phrase repeats because the owner wrote overlapping wording into both
the goal and its step. **The concatenation is correct.** The same shape
appears across `id=43`, `97`, `98`, `99`, `100` and `137`–`143`, always
with the colon exactly where the two fields meet.

**The keyboard-only experiment logged against QA-04 is no longer needed
and is withdrawn.** Second finding closed on this board, and this one
closed by reading the store rather than by a fix.

---

### QA-18 · Planner · no duplicate guard on insert
**Severity: MEDIUM — the first finding on this board with a DATA
consequence rather than a display one**
**Found:** 2026-12-02.

    2026-07-26  x2  gap=09:08:01 -> 09:08:03   ← 2 seconds
    2026-07-04  x3  gap=00:46:07 -> 00:47:25   ← 78 seconds

Two identical titles on one day **two seconds apart** is a double-click
on ✚, not a decision. Nothing rejects or warns about it, and the rows are
now permanent in his planner.

**Scoped honestly: one confirmed instance.** The 78-second triple is
plausibly deliberate re-entry and is NOT counted as evidence. An earlier
read of this table by eye suggested five duplicate pairs; running
`GROUP BY day, title HAVING COUNT(*)>1` found two cases, one of which
does not qualify. The query is the evidence; the eyeball was wrong.

**Why it matters more than a cosmetic finding.** Every other open item on
this board either hides information or draws a useless control. This one
writes a row the owner did not ask for and cannot see is wrong.

---

### Planner — observed, not graded
`id=51` stores `'pay rent'` with `minutes=1000`. The on-screen hint reads
*add minutes like "Email (15m)"*; the owner entered 1000 meaning dollars.
1,000 minutes is 16.7 hours. The field accepts any integer with no sanity
bound. His entry, his data — recorded because an unbounded `minutes`
column will eventually matter if anything ever sums it.

`id=80` holds a ~2,000-character QA report pasted into a single task
title. The field takes unbounded text. Not a defect; it shows the owner
using the planner as a scratchpad, which the design permits.

## FIX SCHEDULE — ordered by Eisenhower, costed in Pomodoro blocks
**Authorised by the owner 2026-12-02**, in his words: *"Let's go ahead and
put it on record that it should be fixed and a time set aside to address
it… ordered according to the Eisenhower matrix… and then we're setting
aside Pomodoro cycles and that gives us a schedule to follow."*

**Nothing in this table is worked until the sweep closes.** Five areas
remain. This is the plan, not the permission.

**Sweep closed 2026-12-02. Work authorised 2026-12-03**, in his words:
*"We had a batch of bugs that we were gonna fix… let's start taking care
of that batch."* The table above stands as written; progress is recorded
in the work log below, so the plan and what actually happened stay
separately readable.

A block is 25 minutes. Estimates include writing the test, not just the
edit — a fix without a guard against its own return is not finished.

### WORK LOG

#### Block 1 — CLOSED 2026-12-03 · QA-24, QA-17, QA-05 · 4 blocks estimated
Three one-line fixes taken together because all three are single-keyword
edits in the same file, and one commit with one test module costs less
than three.

| # | Change | Where |
|---|---|---|
| QA-24 | `getattr(state, …)` → `(_state.get("floating_toolbar") or {}).get("host", "main")` | `sentinel_personal_development.py` ~1681 |
| QA-17 | `eliminate` subtitle → `"Not Urgent, Not Important"` | ~27529 |
| QA-05 | `wrap=tk.NONE` → `wrap=tk.WORD` on the Topics compose pane | ~19940 |

Each edit carries an inline comment naming the finding, the date, and
why it survived. The comment is part of the fix: the next reader of line
1681 should not have to find this board to learn that nine neighbours
already used `.get`.

**Static gate:** `tests/test_qa_sweep_2026_12_fixes.py`, 7 tests.
- QA-24 gets three: a scan forbidding `getattr(self._load_handoff_state(`
  anywhere in the shell, a check that the dock host is read from stored
  state rather than hardcoded, and one that pins the Python behaviour the
  defect depended on — `getattr` on a dict falls through to its default.
  If Python ever changes that, the gate can go; until then the test says
  out loud why the bug was silent.
- QA-17 gets a gate that reads **all four** quadrant subtitles together
  and requires each to state its grid coordinate. It checks them the way
  the owner found the defect: side by side, not one at a time.
- QA-05 gets a gate forbidding `wrap=tk.NONE` in the shell, plus one
  holding `wrap=tk.WORD` above 30 occurrences so the convention is
  defended from both directions.

**A gate that scans source text matches its own documentation.** The
first run failed twice — on the QA-05 comment that quotes `wrap=tk.NONE`
and the QA-17 comment that quotes *"Lower priority / can wait"*. Both
gates now read code lines only, skipping lines whose first character is
`#`. This is a real trap and not a one-off: every fix in this batch is
commented with the pattern it replaced, so **every text-scanning gate
written for this batch must skip comments or it fails forever.**

**Suite:** 643 passed, 15 skipped. Baseline before Block 1 was 636
passed, 15 skipped — 636 + 7 new = 643, with the skip count unchanged.
No regression.

#### Block 2 — CLOSED 2026-12-03 · QA-18, QA-23 · 3 blocks estimated
Both are *the app knows something and never says it*. Both turned out
larger than the board had them costed, and in both cases **the board's
own prescription was wrong because it was written from reading one
function instead of the call chain.** That is the finding of this block.

**QA-18 — the planner had SIX insert sites, not one.**
The board costed this as "add a duplicate guard". Reading the file found
`INSERT INTO planner_tasks` at six places: the bills panel's *To planner*,
the Planner's own ✚, the Goals *Add to calendar*, the guided flow's carry,
the master-task scheduler, and the appointment maker.

**One of the six already had the guard** — the flow carry, which called
`lyceum.flow_carry.is_duplicate_task`, a pure kernel with six of its own
unit tests in `tests/test_flow_carry.py`. So the rule was not missing. It
was written, tested, documented *"the carry must never double a day"* —
and five callers did not use it. A guard added only at the ✚ button would
have left four other buttons able to reproduce the owner's duplicate
rows.

The fix is one new method, `_planner_insert_task(dstr, title, minutes)`,
and all six sites now route through it. It returns `(rowid, status)` with
status `"added"` / `"duplicate"` / `"empty"` rather than a bool, because
*already there* and *nothing to add* need different sentences, and a
silent decline is a defect (shop law 3). Every caller now says which
happened.

Two call sites needed more than a swap:
- **The appointment maker** stores `appointments.planner_id`. A refused
  insert would have left the appointment pointing at nothing, so on a
  duplicate it now looks up and links the planner row that is already
  there. The appointment is still created; only the second identical
  planner line is refused.
- **The master-task scheduler** still marks the task `scheduled` on a
  duplicate. The day genuinely does hold that task, which is what the
  status column records — only the doubled planner row is refused.

**QA-23 — the prescribed fix would not have worked, and the copy branch
was silent too.**
The board said: *"Fix: one `else`. `set_status("📚 Already in your
Library")` on the early-return path."* Reading the caller showed why that
fails. `open_file` runs `_ensure_book_in_library`, then immediately
`_load_book`, which ends with its own
`set_status("Loaded: … — N words. …")`. **Any message set during filing is
overwritten before it can be read.**

Which also means the `"📚 Added to Library: {title}"` confirmation that
already existed on the copy branch **has never actually been visible
either.** QA-23 was recorded as one silent branch. It was both of them.
The board said *"The confirmation lives inside the copy branch only"* —
true of the source, false of the screen.

So the outcome leaves the function as data: `_ensure_book_in_library` now
returns `(path, note)`, `_load_book` takes an optional `filing_note=""`
and folds it into the final status, and `open_file` passes it through. The
note is also shown when the text fails to load — the book *was* filed,
and that is a separate fact from whether it opened. The three other
`_load_book` callers are untouched by the default.

**A static gate can pin the wrong thing.** `tests/test_wheel_area_buttons.py`
asserted that `_build_goals_panel` imports `is_duplicate_task`. Moving the
check into the shared helper broke that assertion — correctly, by its
letter. The requirement it defends is *"the carry must not double a
day"*, not *"the goals panel imports that one name"*, so it was
**re-pointed to assert the panel writes through `_planner_insert_task`,
never relaxed or deleted.** A gate that encodes a location instead of a
requirement will fight the next correct refactor.

**Second confirmation of the comment-scanning trap**, and worse than
Block 1's. The QA-23 gate *"filing never announces from inside"* failed
against the fix's own **docstring**, which quotes the `set_status` call it
had to stop making. Skipping `#` lines does not help with a docstring.
That gate now walks the **AST** and asks whether the function contains a
real `self.set_status(...)` call node — a parse tree cannot see prose at
all. **Rule for this batch: a gate that asks "does this code CALL x"
parses; only a gate asking "does this literal appear" may scan text.**

**Honest limit on this block's coverage.** No test in this repo imports
the Tk shell, so `_planner_insert_task`'s wiring — that it hands the
day's titles to the kernel and returns the right status — is verified by
static gate only. The *decision* it delegates is covered behaviourally by
the six existing `is_duplicate_task` tests. The glue is not executed by
any test. Recorded rather than papered over.

**Suite:** 651 passed, 15 skipped (643 + 8 new).

#### Block 3 — CLOSED 2026-12-03 · QA-01, QA-13 · 3 blocks estimated
The two halves of the same disagreement: **the status line and the state
not matching.** QA-01 is the app knowing something and not saying it;
QA-13 is the app saying something it no longer knows. Fixed together
because they are one fault read from opposite ends.

**QA-01 — the box had three silences, not one.**
The board costed the hint line. Reading the function found three paths
that said nothing:
1. **No contract on screen.** ENTER commits, ESC cancels, the toolbar's
   💾 commits — all of it lived in the docstring. Now a muted line sits
   under the field. It **leads** with "Enter saves" on purpose: per
   `b24d9d3`, the front of a label survives every window width, so the
   word that must never be clipped goes first.
2. **Leaving with typed text.** ✕ or ESC destroyed the window and the
   text with it. This is worse than shop law 3's silent decline — *a
   decline at least speaks.* `_close()` now reports what was dropped and
   names the key that would have saved it, so the loss is visible at the
   moment it happens instead of days later.
3. **Enter on an empty field** closed the box and called nothing at all.
   It now says so.

`_close()` takes `discard_notice` so that a commit is not reported as a
discard — the notice belongs to the abandon path only.

**QA-13 — the structural fix, not the one-line patch.**
The board offered both options and said which was real: *"call
`_ai_update_coach()` after the clear, **or** bind `<<Modified>>`… The
second is the real repair; the first patches this one call site and
leaves the next one to be found."* Taken at its word.

`chat_input` is now bound to `<<Modified>>` as well as `<KeyRelease>`, so
any **programmatic** edit — Send's clear, and whatever clears or prefills
that box next — re-asks the coach. `_ai_update_coach` was never wrong; it
blanks the line for empty text correctly. It was never *asked*.

**The idiom was already in the house.** `<<Modified>>` fires on the flag
*changing*, so a handler must ignore the transition back to False or it
re-enters itself. The shell already had that guard-and-reset in three
places (`_on_notes_modified` and two others); this matches it rather than
inventing a fourth shape. `<KeyRelease>` is deliberately **kept** — the
coach is read-only, cheap and idempotent, so being asked twice costs
nothing, and keeping the binding that already worked means this fix
cannot make live typing worse.

The gate also pins the half that was never broken — that empty input
blanks the score line. If that ever goes, asking the coach more often
makes the defect worse instead of better.

**Suite:** 659 passed, 15 skipped (651 + 8 new).

---

#### Block 4 — CLOSED 2026-12-03 · QA-09, QA-22 · 3 blocks estimated
The two accessibility findings, and the two where this board had already
warned that a repaint or an assumption would not do.

**QA-09 — the wrap fix was not the whole fix.**
The board said the root cause was shared with QA-05 and added the right
caution: *"a shared root cause is a hypothesis until the second symptom
is confirmed gone."* Re-reading `_ftb_paint_read_highlight` found that
the hypothesis is only half right.

`.see()` brings **one** index into view, and the call was
`see(start_idx)` alone. QA-05's wrap change closes the **horizontal**
escape route — wrapped text has no right edge to run past. It does
nothing about the **vertical** one: a spoken range covering several
wrapped lines has its start in view and its tail below the fold, so the
voice still reads what the screen has scrolled past.

Now `see(end_idx)` then `see(start_idx)`. The order carries the whole
fix: reading runs forward from the start, so when the range is taller
than the pane it is the start that must be on screen, which means the
start is seen **last** and has the final say.

**The owner's live re-test is still required** and is not replaced by
this. He was describing a horizontal symptom in a `wrap=tk.NONE` pane;
that pane now wraps, and whether the symptom is gone is a thing only he
can see. The vertical defect fixed here is a second instance found while
checking the first.

**QA-22 — both halves, as the board demanded.**
*"Repainting Open a different blue fixes the collision and leaves the
Level A failure untouched. Both halves, or neither."*

*Half 1 — the state signal.* `_show_study_tab` set
`bg=ACCENT_CYAN, fg="white"` and nothing else: colour was the entire
"you are here" indicator, which is **WCAG 1.4.1 Use of Color at Level
A**. The active tab now also carries a leading `▸` marker and an
underlined label. Either alone satisfies 1.4.1; both are kept because a
glyph survives a font that ignores underline, an underline survives a
font missing the glyph, and the marker is real text so it reaches a
screen reader as well as an eye. The colour stays — it was never wrong
on its own, only insufficient alone. The stored plain label is restored
when a tab goes inactive, or the markers would accumulate into
`▸ ▸ ▸ Card Grid`.

*Half 2 — the identity collision.* `ACCENT_CYAN` was simultaneously the
active-tab background and 📂 Open's permanent colour: same constant, same
white 9pt bold label, same `padx=6, pady=5`. Open now has
`ACCENT_FILE = "#9a3412"`.

Three constraints decided that value, not taste:
- **Not another blue.** He asked how many blues the bar was carrying.
  The answer must not grow by one. The gate asserts the red channel beats
  the blue one, so "warm" is pinned rather than hoped for.
- **Not one of the strip's four.** The row after the tabs already runs
  Open · Library (purple) · Prompts (green) · Review (indigo). A fifth
  colour had to be outside all of them.
- **It had to pass on its own.** `ACCENT_CYAN` measures **3.68:1**
  against white — it *fails* 1.4.3 AA for 9pt bold, so Open was
  inheriting a contrast failure along with the collision. `ACCENT_FILE`
  is **7.31:1**. The gate recomputes this from the constant, so a later
  palette pass cannot quietly drop it below the line.

**Deliberately left for QA-20.** Tabs keep `activebackground=ACCENT_SLATE`,
so a *hovered* tab and a *resting* Open are still different-but-adjacent
greys-and-warms. Hover is transient, under the user's own cursor, and is
not a state indicator — and after half 1 the active tab no longer depends
on colour at all. The whole-palette question belongs to QA-20 (5 blocks),
not to a patch inside QA-22.

**Suite:** 667 passed, 15 skipped (659 + 8 new).

---

### DO NOW quadrant — CLOSED. All 9 findings fixed, 2026-12-03
| Block | Findings | Suite after |
|---|---|---|
| 1 | QA-24, QA-17, QA-05 | 643 |
| 2 | QA-18, QA-23 | 651 |
| 3 | QA-01, QA-13 | 659 |
| 4 | QA-09, QA-22 | 667 |

Nine findings, 31 regression gates, four commits, **zero regressions** —
the suite rose 636 → 667 and the skip count never moved off 15.

### What this fix phase taught, beyond the nine fixes

**Four of nine findings were costed wrong on this board, all in the same
direction — too small.** QA-18 was written as "one guard" and was six
call sites. QA-23's prescribed fix would not have worked at all. QA-01
was "one hint line" and was three silences. QA-09 was "no separate fix
expected" and had a second, vertical instance.

Every one of those miscostings has the same cause: **the fix was written
while reading the function the defect lived in, without following the
call chain out of it.** QA-23 is the clearest case — the prescription
`set_status("Already in your Library")` is correct about the branch and
wrong about the program, because the very next call overwrites it.

**Rule for the next sweep's fix column:** a fix that changes one keyword
can be costed from the finding. A fix that has to *announce* something,
or that *writes* something, cannot be costed until its callers have been
read. Those two were 4 for 4.

**A gate that scans source text matches its own documentation.** This
fired **three times** in one batch, each time harder to see than the
last:
1. The QA-05 gate matched the comment quoting `wrap=tk.NONE`. Fixed by
   skipping lines starting with `#`.
2. The QA-23 gate matched the **docstring** quoting `set_status`.
   Skipping `#` lines does not help with a docstring. Fixed by walking
   the AST.
3. The QA-09 gate matched the comment quoting `target.see(start_idx)` —
   **after** lesson 2 had already been written on this board, and I did
   not apply it.

Every fix in this batch is commented with the pattern it replaced,
because the next reader of the line should not have to find this
document. That practice and text-scanning gates are in direct conflict.
**Settled rule: a gate asking "does this code CALL x" or "in what ORDER"
must parse the file. Only a gate asking "does this literal appear
anywhere" may scan text.** The third failure is the evidence that writing
a rule down is not the same as following it.

**A static gate can pin the wrong thing.** `tests/test_wheel_area_buttons.py`
asserted that `_build_goals_panel` imports `is_duplicate_task`. Moving
that check into a shared helper broke the assertion — correctly, by its
letter, while improving the program. It was **re-pointed** to assert the
panel writes through `_planner_insert_task`, never relaxed. A gate that
encodes a location rather than a requirement fights the next correct
refactor.

#### Block 5 — CLOSED 2026-12-03 · QA-06 + the quadrant naming · the two he had to rule on
He answered both: **QA-06 yes** (topics nest), **naming option (a)** (keep
the label, move the schema). QA-14 he closed himself as a **pass** — the
harvested definition matches the book, and only he has the .docx.

**QA-06.** `topics` gains a nullable `parent_id`; NULL means top level, so
every existing row stays what it was and nothing is backfilled. Ordering
and indent rules are a pure kernel, `lyceum/topic_tree.py`, with 19 tests
and no display or database.

Four behaviours are deliberate, each with a test: an orphaned `parent_id`
shows at top level rather than hiding the row; a cycle cannot hang the
list; self-parenting is ignored; a grandchild is clamped rather than
dropped. **The invariant with its own test is "every row given is a row
returned"** — a hierarchy bug that silently drops a topic is the
expensive kind, because he has no reason to suspect the list rather than
his own memory.

A child is drawn with a `└` as well as an indent. Indentation alone
conveys structure by position, which is the same error as conveying state
by colour alone — QA-22's lesson, applied before anyone had to find it
twice.

**The new-subtopic action got a VISIBLE button**, not just a menu entry.
The panel's convention is that secondary actions live on the right-click
menu, but **QA-08 and QA-10 on this board are both "the feature is in a
menu and he never found it"** — putting a brand-new capability there
would be committing a known defect on purpose. Refiling an existing topic
is on the menu; creating one is on the button.

Every refusal speaks: filing a subtopic under a subtopic names the
grandparent to use instead, refiling with no eligible parent says which
of the two reasons applies, and **Delete now states that subtopics are
promoted rather than deleted.** `ON DELETE SET NULL` is the safe
behaviour but not what a user assumes of a delete, and a confirmation
that understates what it does is worse than none.

**The naming decision.** His "yes" could not pick among three options, so
the record states what was inferred and from what: he twice described his
own matrix as *"do now, defer, schedule, delegate"*, and during QA-17 he
chose to keep "Do Later" on screen. Option (a) is the one matching how he
actually thinks about that box. **He was right from the start and the
record now says so** — the foreman corrected him off the schema, and the
correction was wrong.

The migration moved 16 `matrix_task_log` rows and one empty `eisenhower`
row, **verified against a COPY of the live database**: 112 log rows before
and after, his 1,651-character Do Now body untouched, idempotent on a
second run.

**The tripwire fired exactly as designed.**
`test_designlaws.py::EisenhowerQuadrantVocabularyTest` asserted that BOTH
the label and the old key were present, so resolving the mismatch either
way would fail the suite and force the commit message to name the winning
option. Its job is now to hold the resolution instead of recording the
disagreement.

**Found while renaming — QA-17 had a second instance.** The notes context
menu still read *"Do Later (Lower priority)"*, the same phrase that
defines Important-Not-Urgent. One finding, two places; the sweep saw one.

**Caught by an existing gate:** the new parent-chooser dialog had
`pady=(0, 12)` in a `tk.Frame` **constructor** — Rule A, a crash this
project already fixed project-wide once. The linter caught it on the
first run.

**Suite:** 687 passed, 15 skipped.

#### Block 6 — CLOSED 2026-12-03 · QA-19 · the vocabulary collision
**The repair is to stop sharing the vocabulary, not to align the two
palettes.** Aligned palettes leave two unrelated systems speaking one
language and waiting to drift again. Load tiers are now
**LIGHT / MEDIUM / HEAVY**, which say what they measure; the Priority
Matrix keeps its colour accents, which are genuinely colours there. Only
one of the two systems was lying about what it measured.

New kernel `lyceum/zones.py` holds tiers, ranges, labels, colours and the
legacy mapping — imported by the shell, `grid_cards` and `srs`, which each
used to carry their own hard-coded triple. **Three copies meant three
chances to disagree.** 24 unit tests.

**Thresholds did not move.** Only names. Every boundary in
`tests/test_util.py` is the same number it always was.

**The direction of the legacy mapping is the finding.** `GREEN` → `HEAVY`,
not `LIGHT`. Mapping it by how the colour *feels* would have silently
re-tiered every card he owns; his A1 is the Riemann hypothesis, filed
`green`, and it is not light reading.

**A quieter bug surfaced underneath.** `_load_meta` coerced any
unrecognised zone to the DEFAULT, which is the heaviest tier — so an
existing sidecar reading `RED` (the EASIEST tier) would have been
silently re-tiered to the hardest. Normalizing at that one chokepoint
maps it to LIGHT, which is what the file actually said. The rename found
a mis-tiering bug that had nothing to do with the rename.

**The table rebuilds.** Two tables store a tier behind a `CHECK`, and
SQLite cannot `ALTER` a `CHECK`, so each was rebuilt. This was the most
invasive operation of the whole fix phase, so it was written to be
boring: guarded on the old `CHECK` text still being present (which is
what makes it idempotent), columns copied **by name** from
`PRAGMA table_info` so a table that has gained a column is not truncated,
the new `CREATE` built by rewriting the stored one rather than retyping
the schema, one transaction per table, and **the row count asserted
before the original is dropped** — a short copy rolls back instead of
losing rows.

Verified twice against copies of the live database, never the live file:
- **His data:** 17 rows GREEN → HEAVY. Counts, titles, `card_id` values
  and column lists identical; `foreign_key_check` clean,
  `integrity_check` ok; second run a no-op.
- **Synthetic:** every row is GREEN in his database, so YELLOW and RED
  were **untested paths**. Planted both and confirmed per-row:
  `YELLOW → MEDIUM`, `RED → LIGHT`, `GREEN → HEAVY`. Testing only the
  data you happen to have is how the other two mappings ship broken.

**A test named this bug correctly and still missed it.**
`test_grid_cards.py::test_a_load_without_a_zone_uses_the_app_wide_mapping`
carried the docstring *"or the word GREEN means two different things
inside one program"* — and passed throughout, because its scope was the
READING surfaces, where the vocabulary really was consistent. The
collision was with the Matrix, which that test never looked at. **A gate
can describe a defect in its own words and still miss it by being scoped
to one subsystem.**

**Recorded, deliberately not changed — the default tier.** The old
default was `GREEN`, i.e. **HEAVY**: every card and book has been
defaulting to the HARDEST tier, load 8. That is almost certainly not
anyone's intention; it simply read as innocuous while spelled "GREEN".
It is preserved so this rename changes nothing about behaviour.
**Owner's call:** should a new card default to MEDIUM instead? Changing a
default changes how everything filed from now on is tiered, which is not
a rename's business.

**Also left for him:** `ACCENT_CYAN` and `ACCENT_TEAL` remain 1.02:1
apart — the same colour under two names. Which one moves is a design
choice, and after QA-20's ink fix both pass AA, so nothing is failing a
standard while it waits.

**Suite:** 720 passed, 15 skipped.

#### Block 7 — CLOSED 2026-12-03 · QA-20 · the whole palette, measured

**He found this one.** Two questions, asked together: were the
near-identical blues on the toolbar a defect, and did the button colours
and sizes meet what Britain, Scotland and Germany publish for dyslexia,
ADHD, dysgraphia and autism? He guessed it was "maybe cosmetic".

It was not cosmetic. Measured against **WCAG 2.1 SC 1.4.3 Contrast
(Minimum)** at the size the shell actually draws, **ten of sixteen
accent colours were carrying white labels below the 4.5:1 floor.**
`ACCENT_MIC` was at **2.77:1** — under even the relaxed large-text
figure, which it does not qualify for anyway.

**Why 4.5:1 and not 3:1.** The spec allows 3:1 for *large* text, defined
as ≥18pt regular or ≥14pt bold. This shell ships **11pt bold buttons and
a 9pt bold tab strip**. Both are below that threshold, so the shortcut
that would have declared the palette compliant without changing anything
is not available. `required_ratio()` is a function rather than a constant
for exactly this reason: no call site has to remember whether 11pt bold
counts as large. It does not.

**Why the fix is the INK and not the fills.** The obvious repair is to
darken each failing colour until a white label passes. That trades one
failure for another: the page is near-black, so every step darker pushes
the button toward failing **1.4.11 Non-text Contrast** against its own
background. This board had already recorded the trap — *raising one ratio
lowers the other, so a fix must satisfy both at once or it will merely
move the failure* — and `tests/test_contrast.py::TheTrapTest` is now that
sentence made executable, with a worked example: `#0b5121` passes 1.4.3
with a white label and fails 1.4.11 against the panel.

Measuring both inks gave a better answer. **Nine of the ten failures are
BRIGHT colours, and a bright fill with a near-black label passes 1.4.3
comfortably and passes 1.4.11 against a dark page** — brightness is
precisely what the page lacks. So **not one hue changed.** Every
colour-coded meaning he assigned survives; only the label ink moves, and
it moves by measurement.

**One colour could not be saved by ink.** `ACCENT_SKY #0284c7` measured
4.10:1 with white and 4.36:1 with the dark ink — failing *both*. It is
now `#38bdf8`: **8.33:1** with dark ink, 6.83:1 against the panel. That
was the only hue change in the block, and the gate re-derives the figure
rather than trusting this paragraph.

**The second palette, which the first pass missed.** The mechanical
rewrite matched `bg=ACCENT_X` and `fg="white"` on one line, and it
reached 203 sites. Forty-three were left. The easy conclusion — that
those sit on non-accent backgrounds and are exempt — was wrong. Most are
painted from **data tables**: time-audit categories, asset buckets, the
seven wheel-area colours, the three door colours. The colour arrives as a
loop variable, so no same-line rule could see it. Measured, **six of
those twenty-one were below the floor** (`#16a34a`, `#0891b2`, `#0d9488`,
`#d97706` twice, `#16a34a` again). A button painted from a table is still
a button. All now route through `_ink()`, which is strictly better than a
constant would be, because the ink is computed from whatever the table
holds today.

**Two sites needed reading rather than a rule:**
- The savings-box status label sits on the dark panel, not an accent —
  routed anyway, so there is one rule rather than one rule and an
  exception.
- **The life-area badge takes its background at run time** from whichever
  of seven area colours is selected, applied by a later `.configure()`.
  An ink fixed in the constructor would be measured against whichever
  area happened to be selected first and wrong for the other six. The
  ink is now repainted *with* the fill, and the gate parses
  `_paint_area_badge` to check it.

**Why this is a kernel, not 263 careful edits.** `fg="white"` was written
at 175 sites and `activeforeground="white"` at 88. A rule applied by hand
263 times is 263 chances to get it wrong. `lyceum/contrast.py` applies it
once, computed from the published formula, so **a colour added next year
cannot quietly ship below the line** — `_accent_constants()` harvests the
palette from the source rather than listing it, and the gate measures
whatever it finds.

**The helper is allowed to degrade, the audit is not.** `ink_for()` runs
at 263 call sites, a dozen fed from data tables, and Tk also accepts
names like `"red"` that this module cannot measure. A helper applied that
widely must not be able to take the window down over a colour, so an
unmeasurable background returns the light ink — exactly what shipped
before QA-20, so the worst case of the new rule is the old behaviour.
`audit()` does the **opposite** and reports `measurable: False`: if it
quietly skipped what it could not measure, the gate would read silence as
compliance. A silent decline is a defect (shop law); a documented,
tested, no-worse-than-before default is not.

**Two independent implementations.** The gate does not import
`lyceum.contrast`. It carries its own copy of the luminance formula and
recomputes every ratio, so the kernel and the gate have to agree or the
suite fails. The shell is also asserted *not* to contain the weights
(`0.7152`), so the formula exists in exactly one place in the project.

**The gate was verified by breaking the code three ways.** A gate that
cannot fail is decoration, so each assertion was proven to bite:
reverting `ACCENT_SKY` to the failing blue, restoring one hard-coded
white label, and stopping the badge from repainting its ink. All three
failed the gate; the source was restored and byte-compared afterward.

**Suite:** 754 passed, 15 skipped (720 + 34 new: 26 kernel, 8 gate).

**Still the owner's call, and nothing is failing a standard while it
waits:** `ACCENT_CYAN` and `ACCENT_TEAL` are 1.02:1 apart — the same
colour under two names. Which one moves is a design choice.

**QA-21 is NOT closed by this block.** Target size needs `winfo_height()`
on live buttons; see below.

---

#### Block 8 — CLOSED 2026-12-03 · the Do Later batch, as ONE convention

The board's own instruction for this group was *fix these as one sweep,
not six patches* — because five of them are the same defect and two are
the same dead control. Taken together they are:

> **A label is shown at a width it can be READ at, a cut is shown as a
> cut, and a control is drawn only if it can act.**

That rule now lives in `lyceum/labels.py` (25 tests) rather than in
whoever edits the next line.

**QA-03 — the mechanism turned out to be exact.** `Voice not` was not a
width that needed nudging. The button is **created** saying `🎤  Voice`
and the idle-restore reconfigures it to `🎤  Voice note` — *one state
under two spellings, five characters apart* — and inside a PanedWindow
the pane keeps the width it was given. Both sites now use `MIC_IDLE`, and
the button is sized from `widest(MIC_LABELS)`, so a fourth state added
later cannot clip either. The voice picker's guessed `width=12` is now
measured from the voices actually installed on this machine, capped so
one freakish driver name cannot push the bar off the window.

**QA-15 — the board filed one dead scrollbar and there were three.**
Topics' compose pane, the Glossary definition pane and Commentary each
carried a horizontal `Scrollbar` on a `wrap=tk.WORD` Text. With word wrap
no line can exceed the pane — Tk character-wraps even a single word too
long to fit — so `xview` stays pinned at 0.0–1.0 and the bar has no range
to travel. All three are gone, with their `xscrollcommand` bindings.
**One of the three was a bar from QA-07's count**, so that finding's
"four vertical scrollbars" problem is now smaller than it was filed as.

**QA-08 / QA-10 — the board said settle the cause before fixing, and it
was settled statically.** Either something hid `📌 Add to topic…` in the
state he was in, or the menu was too dense to read. The item is added
**unconditionally** — no branch, no condition — which rules out the
larger defect and leaves density. It was **item 31 of 33, three lines
below the Copy he opens the menu to reach.**

So the fix is position, not another control. The three
send-the-selection-somewhere actions now **open** the menu, above the
clipboard verbs. The clipboard verbs lose nothing by being second: he
already knows where they are, which is how he found them in the first
place. A gate asserts `📌 Add to topic…` is parsed as appearing *before*
`Copy`, that all three are in the first four items, that **none is listed
twice** — hoisting without removing would be a new defect in the fix's
clothes — and that the item has not become conditional, because that
would be a different and larger defect that position would not help.

**QA-11 — the repair belongs at save, not at prefill.** The stamp *has*
to end in `" — "`: it is prefilled into an entry box and he types after
it, so there is nowhere else to put a separator. If he typed nothing, the
separator had nothing to separate, and the note saved as
`Mon Nov 16, 2026 · 21:23 —`. `clean_title` strips a trailing separator
at save and leaves a leading one alone — a title he chose to begin with a
dash is his business.

**QA-12 — confirmed in code, then labelled rather than removed.** The
stamping points are now verified: the **title** is stamped by
`_new_study_note` when ✚ New is pressed, `created_at` by `_save_study_notes`
when 💾 Save is pressed. So the 46-minute gap is how long he spent
writing, and it is worth keeping — it records when a thought *started* as
well as when it was filed. The save confirmation now says which is which.
A gate asserts the split **survives**, so a later pass cannot "tidy" this
by stamping the save time into the title and lose the start time.

**QA-16 — the app computed 36 characters into a pane that drew four.**
Two causes, both fixed: the left pane was `stretch="never"`, so widening
the window could not help, and the preview length was a constant that had
never been checked against the pane. The pane stretches now, and the
budget is asked of the widget — its pixel width, less the date column and
the scrollbar, divided by one character's width in its own font (the list
is Consolas, so that is the real answer rather than an average). A floor
covers the first draw, when `winfo_width()` is still 1.

**QA-25 — the size is no longer guessed at all.** `830x36` for a bar that
draws as two rows, with `minsize(160, 30)` permitting worse. The widgets
are now built **first** and the window asks *them*: `update_idletasks`,
then `winfo_reqwidth` / `winfo_reqheight`, clamped to the screen, with the
remembered position preserved and the measured need used as the floor so
it cannot be shrunk back to broken by hand. **A guessed number cannot
survive a control being added, and several have been added since 830×36
was written** — which is why the fix is a measurement rather than a
bigger number.

**Suite:** 806 passed, 15 skipped (754 + 52: 25 kernel, 27 gates).

**The comment trap fired a FOURTH time — in a gate written after the rule
was settled.** The QA-25 gate scanned the file for `830x36` and failed on
*the comment recording the fix*. Three earlier instances are already on
this board with the rule spelled out. The repair was the same as before
(parse the call arguments instead), but the lesson has changed: **writing
the rule down three times did not make it automatic. What finally worked
was the question "is this a question about text, or about code?" asked
before the gate is written** — and `830x36` is a question about what the
code *passes* to `geometry`.

**One gate of mine was blind and was caught by testing it.** The QA-11
gate asserted `clean_title` appeared *somewhere* in the save path, and
passed while the typed-title call had been reverted to a bare `.strip()`
— the second call, on the derived title, satisfied it. Six of the seven
deliberate reintroductions failed their gate correctly; that one did not,
which is the entire argument for breaking the code on purpose instead of
checking that the gate is green.

---

### Still owed on the Do Now findings
- **QA-09 needs a live re-test by the owner.** Paste two sentences into
  Topics, press 🔊 Read, watch whether the highlight stays visible for the
  whole reading. The horizontal symptom he reported cannot be confirmed
  gone from a code read.
- **QA-22 half 1 needs an eye on it.** The `▸` marker and underline are
  asserted present; whether the tab bar still *looks* right with them,
  and whether the strip still wraps as one uniform row, needs the app
  open.
- **`_planner_insert_task`'s wiring is static-checked only** (Block 2),
  because no test in this repo imports the Tk shell.

### 🔥 Do Now — Urgent & Important · 8 blocks (~3.5 h with breaks)
Things that lose data, mislead the reader, or fail a textbook check.

| # | What | Blocks | Why urgent |
|---|---|---|---|
| QA-18 | duplicate guard on planner insert | 2 | **writes rows he did not ask for** |
| QA-01 | `_prompt_inline` discards input silently | 2 | typed work vanishes with no warning |
| QA-05 | Topics compose pane does not wrap | 1 | 6 control groups; one keyword |
| QA-17 | Do Later subtitle names the wrong quadrant | 1 | **a professor would circle it**; one string |
| QA-13 | prompt score survives the text it described | 1 | shows a number about text that is gone |
| **QA-23** | **Open says nothing when the book is already filed** | **1** | **silent decline; nearly cost a working feature** |
| QA-09 | read-aloud walks off frame while speaking | 1 | he hit this live; accessibility |
| **QA-22** | **active-tab colour IS the Open button's colour** | **2** | **WCAG 1.4.1 LEVEL A — the floor, not the target** |
| **QA-24** | **`getattr` where `.get` was meant — dock host always "main"** | **2** | **the sweep's only real CODE defect; needs a test** |

### 🗓 Scheduled — Important, Not Urgent · 4+ blocks, after decisions
| # | What | Blocks | Blocked on |
|---|---|---|---|
| **QA-19** | **GREEN means two things across tabs** | **4** | **schema CHECK + load map + stored rows** |
| ~~QA-20~~ | ~~10 of 16 button colours fail WCAG 1.4.3 AA~~ | 5 | **FIXED Block 7, 2026-12-03** — ink measured, no hue changed but `ACCENT_SKY` |
| QA-21 | measure real button target sizes | 1 | **needs the app running — the only finding with no codeable part** |
| QA-07 | nested scrolling, ~~four~~ vertical bars | 3 | **PARTLY FIXED Block 8** — the horizontal bar is gone; the outer canvas needs the app running |
| QA-06 | no subtopic hierarchy | ? | **his decision** — `parent_id` or not |
| — | `eliminate` vs "Do Later" key/label | 1 | **his decision**, Assistant-Notes §5 |

### ⏳ Do Later — CLOSED as one batch, Block 8, 2026-12-03
**Fixed as one sweep, not six patches** — the board's own instruction,
followed. Five were the same defect (*the app knows something and never
says it*) and two the same dead control, so they resolved to **one
convention** in `lyceum/labels.py`: a label is shown at a width it can be
read at, a cut is shown as a cut, and a control is drawn only if it can
act.

| # | What | What it turned out to be |
|---|---|---|
| ~~QA-03~~ | toolbar labels wider than controls | **two spellings of one mic state**, five characters apart |
| ~~QA-15~~ | horizontal scrollbar that cannot scroll | **three** dead bars, not one |
| ~~QA-16~~ | preview computed to 36 chars, shows ~20 | two causes: a guessed length AND `stretch="never"` |
| ~~QA-25~~ | undocked toolbar window 830×36 | fixed by measuring, not by a bigger guess |
| ~~QA-08~~ | one-click path to Topics hidden in a menu | item 31 of 33, **unconditional** — density, not hiding |
| ~~QA-10~~ | "📌 Add to topic…" present, unfindable | same cause as QA-08; fixed by position |
| ~~QA-11~~ | auto-title leaves a dangling separator | repair belongs at save, not at prefill |
| ~~QA-12~~ | two timestamps for one note, 46 min apart | **correct behaviour**, now labelled rather than removed |

### 👥 Delegate — Urgent, Not Important · the owner's 10 minutes
| # | What | Who |
|---|---|---|
| QA-14 | does the harvested definition match the book? | **the owner** — only he has the .docx |

### Closed
QA-02 (fixed and field-verified, `b24d9d3`) · QA-04 (resolved by reading
the store; no fix was needed)

### Why this ordering holds
The Do Now column is not "the hard ones." It is the six items where the
app either destroys something, states something false, or fails a check a
reviewer could make from the screen alone. The Do Later column is seven
items that are **genuinely not urgent** — nothing breaks, nothing lies,
and batching them is cheaper than sequencing them. That asymmetry is the
finding of the sweep, not an accident of the table.

---

### Card Grid — PASS, and a question that found a vocabulary collision
Walked 2026-12-02. Four screenshots: the filing form with the Find
results, then the Zone selector set to GREEN, YELLOW and RED in turn.

**Verified passes:**

- `5 filed · next free F1` — the next-free pointer is computed, and
  row-major filling puts F1 after A1–E1
- Zone selector offers exactly the three stored zones
- Find returns scored matches; `describe()` renders `cell — title · zone`
- Cell / Title / Note / Zone / Load form fields all present, Clear form
  and File it both reachable

---

### QA-19 · GREEN means two different things in one application
**Severity: important — vocabulary collision across tabs**
**Found:** 2026-12-02, **prompted by the owner's own question.** He asked
whether the Card Grid should have a SCHEDULE zone. Answering it required
reading `zone_for_load`, and that is where this surfaced.

`lyceum/util.py:12`

    def zone_for_load(load) -> str:
        """Cognitive-load (1-10) -> GREEN/YELLOW/RED reading zone."""
        if load >= 7:  return "GREEN"     # the HARDEST cards
        if load >= 4:  return "YELLOW"
        return "RED"                      # the EASIEST cards

**Load 7–10, the heaviest material, files as GREEN. Load 1–3 files as
RED.** His own screenshot bears it out: A1 is "Riemann hypothesis, most
famous problem in all of math" — about as high-load as a card gets — and
it is filed `green`.

Set against the Priority Matrix walked earlier the same day:

| | GREEN means | RED means |
|---|---|---|
| Priority Matrix | Do Now — urgent & important | Delegate — hand it off |
| Card Grid | **hardest to read** | **easiest to read** |

**Green is "go" in one tab and "hardest" in another.** Same species as
QA-17 — a fidelity error found by comparing two screens of one
application — but materially bigger. The grid docstring argues for "one
vocabulary, not two" and achieves it *within* the reading surfaces
(cards, excerpts and memory cards all share the scale). The collision is
with the Matrix, which the docstring never considers.

**Not a one-string fix.** A schema `CHECK (zone IN ('GREEN','YELLOW',
'RED'))`, the load mapping, every stored row, and the selector. Filed to
**Scheduled**, not Do Now: it is important and it is not urgent, and
rushing a rename across stored data is how data gets lost.

---

### Answered for the record — the owner's two questions
**"Should we have a zone for schedule?"** — **No, and the question is
itself evidence for QA-19.** Zones are cognitive-load tiers on a 1–10
scale, constrained in the schema. "Schedule" is a TIME axis; "load" is a
DIFFICULTY axis. One column cannot hold both, so a card that is RED and
also scheduled has nowhere to go. Scheduling already has a home in the
Planner, which the Matrix feeds. That the question felt natural is
exactly what shared colour names do to two unrelated systems.

**"Can this be used as archival short-term memory for the assistant?"** —
**Yes as memory, no as TIERED memory.** `grid_cards.context()` already
feeds `cards_context`, one of six context sources in AI Chat, so the cards
are reachable. But `zone` appears in only two places outside storage:
validation on write (`grid_cards.py:164`) and the structural checker
(`:378`). **Nothing filters or ranks by it.** `find()` matches on cell
address or word overlap only, and the zone reaches the model as nothing
more than the word `green` appended by `describe()`.

So the assistant cannot be asked for "only the green cards." Adding a zone
filter to `find()` is roughly five lines — **a feature, not a fix**, and
one that should wait for QA-19, because filtering on a colour that means
two things would deepen the confusion rather than pay it off.

**Neither answer was available from the screenshots.** Both took reading
the kernel. The screens display zones prominently enough that assuming
they filter is a reasonable inference, which is worth noting: the UI
implies a capability the code does not have.

---

### Deliberately NOT numbered
The Find results pane renders about one and a half rows of a five-card
list. It has a working scrollbar, so nothing is unreachable — it is a
short pane, not a broken one, and a pane that happens to cut a row in
half is ugly rather than defective.

**Recorded without a QA number on purpose.** This board already carries
five instances of *the app knows something and never says it* and two
dead controls; adding a sixth on thin grounds would inflate the cluster
that the fix schedule is built on. A defect count is only useful if
entries have to earn their place.

### QA-20 · Shell-wide · ten of sixteen button colours fail WCAG 1.4.3 AA
> **FIXED — Block 7, 2026-12-03.** The label ink is now chosen by
> measurement (`lyceum/contrast.py`) at 263 sites. No hue changed
> except `ACCENT_SKY`, the one colour that failed with both inks.
> The fix also closed six colours in the runtime data tables that
> this finding never counted. 26 kernel tests + 8 gates.
**Severity: important — measured against an external standard**
**Found:** 2026-12-02. **The owner raised this**, asking whether the
similar blues were a defect and whether button colour and size met the
guidance Britain, Scotland and Germany publish for dyslexia, ADHD,
dysgraphia and autism. He called it "maybe cosmetic." It is not.

**Measured, not estimated.** Ratios computed from the sRGB relative
luminance formula in WCAG 2.1 against the constants at
`sentinel_personal_development.py:283–309`.

**1.4.3 Contrast (Minimum), white label on button fill.** AA requires
4.5:1, or 3:1 for large text (≥18pt regular / ≥14pt bold). The shell's
buttons use `("Segoe UI", 11, "bold")`, and the TAB BAR uses 9pt bold
— **both are BELOW the 14pt
bold threshold**, so 4.5:1 is the applicable figure, not 3:1.

    ACCENT_MIC     #0ea5e9   2.77:1   FAILS AT ANY SIZE
    ACCENT_GOLD    #ca8a04   2.94:1   FAILS AT ANY SIZE
    ACCENT_LIME    #65a30d   3.09:1   fails at 11pt
    ACCENT_AMBER   #d97706   3.19:1   fails at 11pt
    ACCENT_GREEN   #16a34a   3.30:1   fails at 11pt
    ACCENT_ORANGE  #ea580c   3.56:1   fails at 11pt
    ACCENT_CYAN    #0891b2   3.68:1   fails at 11pt
    ACCENT_TEAL    #0d9488   3.74:1   fails at 11pt
    ACCENT_EMERALD #059669   3.77:1   fails at 11pt
    ACCENT_SKY     #0284c7   4.10:1   fails at 11pt
    ---- passing ----
    ACCENT_PINK    #db2777   4.60:1
    ACCENT_RED     #dc2626   4.83:1
    ACCENT_PURPLE  #7c3aed   5.70:1
    ACCENT_INDIGO  #4f46e5   6.29:1
    ACCENT_SLATE   #475569   7.58:1

**Ten of sixteen fail at the size actually shipped.** `ACCENT_MIC` is the
worst surface in the application; at 2.77:1 it fails even the relaxed
large-text floor.

**1.4.11 Non-text Contrast, button against page background (needs 3:1):**

    BG_PANEL      #1e293b   1.22:1   FAIL
    ACCENT_SLATE  #475569   2.36:1   FAIL
    ACCENT_INDIGO #4f46e5   2.84:1   FAIL

Note the trap: INDIGO passes 1.4.3 at 6.29:1 and fails 1.4.11 at 2.84:1.
A colour can be safe for its own label and still vanish against the page.
Raising one ratio lowers the other, so **a fix must satisfy both at once**
or it will merely move the failure.

---

### The owner's blues, counted and measured
He asked how many blues there are and whether Card Grid should look
different. **Five, and three of them are inside 1.11:1 of one another:**

    CYAN   vs TEAL    1.02:1     (1.00 = identical)
    SKY    vs TEAL    1.09:1
    CYAN   vs SKY     1.11:1
    CYAN   vs MIC     1.33:1
    TEAL   vs INDIGO  1.68:1

**`ACCENT_CYAN` and `ACCENT_TEAL` at 1.02:1 are the same colour under two
names.** The palette carries a duplicate it does not know about.

---

### 1.4.1 Use of Color — PASSES for identity, **FAILS for state**
Colour must never be the ONLY means of conveying information. **Every tab
carries an icon AND a text label**, so Card Grid is distinguishable from
Open by reading the word. **Colour here is redundant encoding, which is
correct practice** — and it is precisely the criterion that would have
blocked a colourblind or dyslexic reader had it been got wrong.

**CORRECTION, entered 2026-12-02.** An earlier line on this board said
1.4.1 passes, full stop. That is only half true, and the wrong half.
Identity passes. **State does not** — see QA-22. The scribe called the
pass before checking what the active-tab highlight actually does.

**Reading surfaces pass comfortably and should not be touched:**

    body text  #f1f5f9 on #0f172a   16.30:1   (needs 4.5)
    muted text #94a3b8 on #0f172a    6.96:1

This is a button problem, not a text problem. Reading is what the
application is FOR, and reading is the part that is right.

---

### What binds this application — stated honestly
| Standard | What it is | Binds Sentinel? |
|---|---|---|
| WCAG 2.1 / 2.2 AA | the real, testable standard | **no law — but it is what an employer tests against** |
| UK Equality Act 2010 + PSBAR 2018 | accessibility regulations | **public sector only** |
| Scotland | the same UK-wide law | public sector only |
| Germany BITV 2.0 | federal public bodies | no |
| Germany BFSG, in force 28 June 2025 | EU Accessibility Act implementation | consumer products placed on market — **not software written for oneself** |

**No law binds a personal desktop tool.** The board will not claim
otherwise. WCAG 2.2 AA is still the right bar, for a different reason:
it is the bar a QA role hands you on day one.

**A warning recorded because the owner named dyslexia specifically: do
NOT add a "dyslexia font."** OpenDyslexic and its relatives have weak to
no empirical support; it is a neuromyth and a reviewer who knows the
literature will mark it down. What *does* have support is spacing, line
length and contrast — and contrast is exactly what these numbers
indict. His instinct reached the right place by another road.

---

---

### QA-22 · Tab bar · the "you are here" colour is another button's identity
**Severity: important — WCAG 1.4.1 Use of Color, LEVEL A**
**Found:** 2026-12-02 **by the owner, from a screenshot.** He asked
whether the Card Grid button "should look differently" and how many blues
there were. Reading the tab bar to answer him is how this was found. The
contrast arithmetic the scribe ran first did NOT catch it.

    # the ACTIVE tab, _show_study_tab() line 19566:
    self._study_tab_buttons[key].configure(bg=ACCENT_CYAN, fg="white")

    # the Open button, permanently, line 18694:
    tk.Button(tabbar, text="📂 Open", ..., bg=ACCENT_CYAN, fg="white", ...)

**`ACCENT_CYAN` is simultaneously the "you are here" signal and the Open
button's permanent identity colour.** Same constant, same white label,
same `padx=6, pady=5`.

**And Card Grid is the LAST tab in the `tabs` list**, so it is the one
that ends up directly adjacent to Open. With Study Notes active the two
cyans sit far apart and nobody notices. With **Card Grid** active they
touch and become indistinguishable — which is precisely the screenshot
the owner sent.

**Two failures, not one:**

1. **1.4.1 Use of Color, Level A.** `configure(bg=ACCENT_CYAN,
   fg="white")` is the ENTIRE active-state indicator. No border, no
   underline, no weight change, no marker. **Colour alone conveys which
   tab you are on.** Level A is the floor, not the AA target, which makes
   this the most serious accessibility finding on this board.
2. **State/identity collision.** Even for a reader with perfect colour
   vision, two adjacent identical buttons give no way to tell "current
   location" from "opens a file."

**Fix shape, so the fix phase does not merely repaint.** The active tab
needs a NON-COLOUR indicator — a bottom border, a leading marker glyph,
or a weight change — and Open needs a constant that is not the active
colour. Repainting Open a different blue fixes the collision and leaves
the Level A failure untouched. **Both halves, or neither.**

### QA-23 · Open · a silent decline that nearly cost a working feature
**Severity: important — a silent decline, per `shop-defect-laws`**
**Found:** 2026-12-02. **The owner reported it as "those files don't go
anywhere — can we delete this button?"** He was wrong about the cause and
right to report it, and asking before acting is the only reason a working
feature still exists.

**What he saw.** Clicked 📂 Open, picked a document from `Desktop › Books`,
and nothing visible happened. No new Library entry, no message. He
concluded Open was a dead end and proposed removing it.

**What the code does.**

    DEFAULT_BOOKS_DIR = r"C:\Users\sbrya\OneDrive\Desktop\Books"
    LIBRARY_DIR       = DEFAULT_BOOKS_DIR      # the SAME directory

    # _ensure_book_in_library, line 2957:
    # Already inside the Library? Nothing to copy.
    if abspath.lower().startswith(lib_abs.lower() + os.sep):
        return path

**The Library IS the Books folder.** His file picker opened at
`Desktop › Books`, so every file he could see was already in the Library.
The function checked, found it present, and correctly returned early.
**There was nothing to add. The feature worked exactly as designed.**

**The actual defect is the silence.** The confirmation lives inside the
copy branch only:

    shutil.copy2(path, dest)
    ...
    self.set_status(f"📚 Added to Library: {title}")

The early return emits nothing. `_refresh_library_list()` additionally
runs only when the Library window is already open. So on the
already-present path the application knows "this is already in your
Library" and says nothing whatsoever.

**Sixth instance of *the app knows something and never says it*** — and
`shop-defect-laws` states the rule outright: **a silent decline is a
defect.** This is the textbook case.

**Fix: one `else`.** `set_status("📚 Already in your Library")` on the
early-return path. No logic change, no schema, no new control.

---

### DECISION RECORDED — the 📂 Open button is NOT deleted
The owner asked whether QA testing could justify omitting the control.
**It cannot, and the opposite is true.** `open_file` is the ONLY path that
copies an **external** book into the Library. Everything reachable from
the Library window is already inside `LIBRARY_DIR`; a book living anywhere
else on the machine can enter the collection only through this button.

**Deleting it would have removed the single import path into the Library**
while leaving the real defect — the silence — untouched. The symptom and
the cause pointed at different controls.

**This is the sweep's best argument for its own discipline.** A
fix-as-you-go session would plausibly have deleted a working feature on a
confident and wrong diagnosis. He reported the symptom and asked rather
than acting, which is precisely what `shop-defect-laws` asks for: *read
the breadcrumbs before diagnosing.*

---

### One observation still open on this area
Whether `_load_book(path)` placed the document's text into the reading
pane is **not determinable from the screenshots.** It runs on both
branches, so the text should have appeared. If it did, QA-23 is the whole
story and the feature is merely silent. **If the reading pane stayed
blank, there is a second and more serious defect underneath**, and the
owner is the only one who can say which.

**Not graded until he answers.** An unverified second defect is not
entered on this board.

### Not a defect — OneDrive sync state
`preview_ISO+IEC+IEEE+29119-3-2013.pdf` displays blue circular arrows
where sibling files display green checks. **That is OneDrive's
sync-pending marker, not an application state.** Recorded so a later
reader does not chase it.

### Library — PASS, and the strongest format evidence on this board
Walked 2026-12-02. Six screenshots: the window with three different books
selected in turn, the toolbar docked above, and the action strip below.

**Verified passes:**

- `6 books — 2.8 MB total` accurate against the folder
- **THREE file formats render end to end**, which no other area proves:

      .docx   7 Strategies for Wealth & Happiness · MONEY Master the Game
      .pdf    preview_ISO+IEC+IEEE+29119-3-2013
      .md     Study-Workflow-Playbook

- **the Chapters pane is per-book, not generic.** MONEY yields "CHAPTER
  6.11 CHARLES SCHWAB", 7 Strategies yields its title page then "NOTICE",
  the ISO document yields "Part 3:". Three documents, three different
  chapter structures, each extracted correctly. **That is a parser test,
  not a smoke test** — the strongest single piece of evidence in the sweep
  that the extraction layer works on real material.
- Pages pane populates per book
- the floating toolbar docks here and its controls operate, exercised live
- the action strip (✚ Add files, 🎨 Harvest terms, 💬 Ambience) and the tab
  shortcuts all respond
- highlight → copy → paste from a book into any tab, exercised live

---

### ✅ QA-23 CONFIRMED and scoped — the copy works, only the UI is silent
The owner's own images close the question left open on the previous area.
**Image 4 shows the ISO PDF selected in the Library with its text
rendering.** The file transferred and `_load_book` parsed it.

His two statements are not in conflict: it did not appear *at the moment
he clicked*, and it *is* present when the Library is opened. That is
exactly what the code does — `_refresh_library_list()` fires only when the
window already exists, and the `set_status("📚 Added to Library")` line
sits inside the copy branch.

**The file was never at risk. Only his confidence in the feature was.**
QA-23 stands as written: one `else` branch. No second defect underneath,
and none is entered.

---

### The duplicate books are NOT an application defect
Four of the six entries are two books stored twice:

    7_Strategies_for_Wealth___Ha00001 (1) (1)
    7_Strategies_for_Wealth___Ha00001 (1)
    MONEY_Master_the_Game00003 (1)
    MONEY_Master_the_Game00003

His earlier file-dialog screenshot shows both `7_Strategies` files at
**367 K with the same timestamp, 6/2/2026 1:40 AM**. The ` (1)` suffix is
**Windows Explorer's download-duplicate marker**; the application's own
collision suffix is ` (2)`, ` (3)` (`_ensure_book_in_library`). These
files were placed in the Books folder by download, bypassing the app
entirely, and the Library simply scans that folder.

**The Library is faithfully reporting what is on disk.** Correct
behaviour, and the `6 books — 2.8 MB` count is right. Cleanup is a file
manager task, not a code change. **Recorded so a future reader does not
open a defect against it.**

---

### Noted without a number — size equality as an identity test
`_ensure_book_in_library` treats two files as the same book when their
byte sizes match:

    if os.path.getsize(dest) == os.path.getsize(path):
        return dest

**Size equality is a weak identity test.** Two genuinely different
documents of identical byte length would be silently treated as one and
the second would never be copied. A content hash would be correct.

**Not numbered: the risk is remote and the failure mode has never been
observed.** Logged so the weakness is on the record without inflating the
defect count the fix schedule is built on.

---

### A layout pattern worth naming before the Do Later batch
Three list panes now show the same shape: the Card Grid Find results, the
Journal entry list (QA-16) and the Library Chapters and Pages panes each
render roughly one and a half rows and clip the next mid-row. Chapter
titles additionally clip horizontally — "2. CHAPTER 6.12 SIR JOHN TEM…".

Only QA-16 is numbered, and deliberately so: there the app *computes* a
36-character preview and displays about twenty, which is a
computation/display mismatch. The others are simply short panes with
working scrollbars.

**But three instances across three areas says the Do Later batch should
be fixed as a LAYOUT CONVENTION for list panes — a minimum row count and
a horizontal strategy — rather than as individual patches.** That is the
batch's design brief, recorded now while the evidence is fresh.

### Prompt Library — PASS, no new findings
Walked 2026-12-02. Six screenshots: the empty form, the prompt pasted in,
the model's reply pasted into Response, then the saved entry appearing in
the left-hand list.

**Verified passes:**

- empty-state form renders with all three fields and the action row
- Title / Prompt / Response all accept and retain pasted text
- **all three fields are REQUIRED** before an entry records
  (`checks = (("Title", title), ("Prompt", prompt), ("Response", response))`),
  so an untitled or half-filled entry cannot be saved. Good design,
  recorded as a pass.
- ➕ Add records; the entry then appears in the left list
- the floating toolbar docks here and its 💾 Save reaches this pane — note
  the source comment at `_prompt_lib_save_from_toolbar`: *"owner QA find
  2026-07-20: Save was missing from the dispatch chain, so edits never
  committed."* **A previous owner QA find, fixed, and still holding.**

---

### ANSWERED — are the three bottom buttons redundant with the toolbar?
The owner asked whether the bottom row could be dropped, given the
toolbar already carries the green/yellow/red traffic light.

**One of the three IS a true duplicate. The other two are not.**

    _mk("➕ Add",             self._prompt_lib_record_entry,  ACCENT_GREEN)
    _mk("+ New",              self._prompt_lib_new,           ACCENT_CYAN)
    _mk("📋 Paste → Response", self._prompt_lib_paste_response, ACCENT_AMBER)

    def _prompt_lib_add_from_toolbar(self):
        self._prompt_lib_record_entry()      # the SAME function

- **➕ Add** — genuinely duplicates the toolbar ✚: same function, same
  validation.
- **+ New** — `_prompt_lib_new` CLEARS the form for a fresh entry. The
  toolbar ✚ RECORDS. Opposite jobs; no toolbar equivalent exists.
- **📋 Paste → Response** — appends the clipboard into the Response box
  specifically. The toolbar has nothing comparable, and this is the
  owner's single most-repeated action: every session ends with the
  model's reply going into that box.

**Verdict: keep all three, including the duplicate.** The toolbar carries
an **Undock** control. Undocked or moved, the bottom ➕ Add becomes the
only way to record an entry — it is a local control sitting beneath the
form it acts on, with a real fallback role.

**And the distinction that matters for the fix schedule: a DUPLICATE PATH
IS NOT A DEAD CONTROL.** QA-03 and QA-15 are controls that do nothing.
This is a control that does the same thing twice. Redundancy beside the
form is a design choice; a scrollbar that cannot scroll is a mistake.
**The argument against the dead controls must not be used to delete this
one.**

---

### A defect NOT logged, because checking dissolved it
The Title field in image 5 reads `# Study Workflow Playbook — living in
the house`, Markdown hash and all, and the left-hand list carries the
`#` through. That reads exactly like an auto-title that forgot to strip
heading syntax — the same shape as QA-11.

**There is no auto-title.** `title = (self._prompt_lib_title_var.get() or
"").strip()` reads the field, and the field is required. **The owner
pasted the hash himself.** His data, not a defect.

**Third time on this board that reading one line further dissolved a
finding**, and the second time in two areas that the owner's own question
led there. Logged so the sweep's hit rate is honest about its misses.

---

### The honesty preamble fired live — and the FSRS fabrication REPRODUCED
The response the owner pasted carries, in one screen, both the warning
and the failure it predicts.

**The preamble, working as designed:**

> BE CAREFUL — … I can sound confident and still be wrong, and you
> cannot tell which from the answer.
> WHY: Wei et al. (2022) found smaller models produce "fluent but
> illogical" reasoning.

**Eight lines later, in the same reply:**

> PRACTICE: Reviewing FSRS decks **(Feynman Style Questions)**

FSRS is the **Free Spaced Repetition Scheduler**. "Feynman Style
Questions" is invented — and it is the **same fabrication recorded
earlier in this project, now reproduced on a second run.** It even lifted
"Feynman" from step 7 of the owner's own playbook and welded it to the
wrong acronym, which is exactly the shape of a fluent-but-illogical
completion.

**This belongs in `MESSAGE_IN_A_BOTTLE.md`, not on this board.** The
application behaved correctly: it grounded the model on his document,
delivered the whole playbook, and printed the warning first. The model is
the limit, not the code.

**A reproducible fabrication is worth more than a one-off.** Twice on the
same acronym makes it a known, documentable limitation rather than an
anecdote — and the owner now has a screenshot in which the warning and
the error sit eight lines apart.

### Observed, not graded — the doubled speaker label
The reply opens `Sentinel:` twice. Most likely the model echoing its own
speaker label into its first line rather than a rendering fault, since
the preamble above it prints once. **Not entered as a defect without a
clean reproduction.**

### Floating toolbar — WALKED, and it yielded the sweep's only code defect
Walked 2026-12-02. **Seven screenshots covering the complete round trip:**
docked at the main dashboard (the default home at the City Gates), the
Study workspace open with NO toolbar, the ⬉ Undock control, the floating
`Toolbar` window with its own titlebar, the ⬊ Dock ▼ control, and finally
the Study workspace WITH the toolbar docked.

**That is the hardest thing in this application to test**, because it has
states rather than contents, and he tested it by photographing every
state in order rather than the endpoints. The sequence doubles as
reproduction steps — which is exactly what it turned out to be.

**Verified passes:**

- undock detaches into a real `Toplevel` with its own window controls
- the Dock ▼ menu enumerates live hosts: Main Dashboard, Study Workspace,
  Session Start, Session End, Library, Planning Hub, Prompt Library,
  After-Action Review, Time Check
- docking to the Study workspace works, confirmed in image 7
- the toolbar's controls operate in every window walked this sweep —
  Study Notes, AI Chat, Topics, Glossary, Commentary, Journal, Matrix,
  Planner, Card Grid, Library, Prompt Library
- closing the floating window re-docks rather than destroying it
  (`win.protocol("WM_DELETE_WINDOW", self._floating_toolbar_dock)`) —
  a thoughtful guard, recorded as a pass

---

### QA-24 · Toolbar · `getattr` where `.get` was meant — the remembered dock host is ALWAYS "main"
**Severity: important — THE ONLY REAL CODE DEFECT IN THIS ENTIRE SWEEP**
**Found:** 2026-12-02. Every other finding on this board is display,
vocabulary, silence or layout. **This one is a wrong expression.**

`sentinel_personal_development.py:1681`

    self._save_floating_toolbar_state(
        target_host=getattr(self._load_handoff_state() or {},
                            "floating_toolbar", {}).get("host", "main"))

`_load_handoff_state()` is typed `-> dict | None` and returns
`json.load(f)` — a plain dict. **`getattr` on a dict looks for an
ATTRIBUTE, not a key.** A dict has no attribute `floating_toolbar`, so
the call returns its default `{}` on every invocation, and `.get("host",
"main")` on `{}` returns `"main"`.

**The entire expression is a hardcoded `"main"`.** The
`_load_handoff_state()` call is evaluated and discarded.

**The proof that it is a mistake and not a choice: nine other call sites
in the same file use the correct pattern.**

    (self._load_handoff_state() or {}).get(...)
        lines 909, 929, 1223, 1617, 2601, 2708, 3363, 4015, 4026

    getattr(self._load_handoff_state() or {}, ...)
        line 1681 — the ONLY one

**One outlier against nine. `getattr` where `.get` was meant.**

**Field consequence, and the owner photographed it.** Every undock writes
`host: "main"` regardless of where the bar actually was, so the toolbar
never remembers it was in the Study workspace. That is precisely the
journey images 3 → 7 document: open Study, no toolbar, go back, undock,
Dock ▼, choose Study Workspace. **His seven screenshots are this bug's
reproduction steps, recorded before either of us knew what they showed.**

**Fix:** `(self._load_handoff_state() or {}).get("floating_toolbar", {})
.get("host", "main")`. One expression. **A test must accompany it** —
this class of error is silent by construction, which is how it survived
in a file with nine correct neighbours.

---

### QA-25 · Toolbar · the undocked window is too small for its own contents
> **FIXED — Block 8, 2026-12-03.** The widgets are built first and
> the window is sized from `winfo_reqwidth`/`reqheight`, clamped to
> the screen, with the measured need as its floor. **Still owed: his
> confirmation** that every control is present once undocked.
**Severity: medium**
**Found:** 2026-12-02.

    geo = "830x36+240+180"
    win.geometry(geo)
    win.minsize(160, 30)

**830 × 36 pixels.** The docked toolbar renders as TWO full rows spanning
the window — Quality / Voice / Read / Entire text / Yellow / Windows /
Normal / A− / A+ on one, and ADHD focus / ✚ Add / 💾 Save / 🗑 Delete /
Tour / Undock on the other. **Thirty-six pixels cannot contain two rows.**

Image 5 confirms it from the field: the floating window shows
`Quality: Accurate | Voice` and then jumps straight to `Tour | Dock ▼`.
**Read, the highlight-colour picker, the voice picker, A− / A+, and the
ENTIRE green/yellow/red traffic light are absent.**

**The controls the toolbar exists for are the ones that vanish when it is
undocked.** And `minsize(160, 30)` permits shrinking it further still.

Sits alongside QA-20 and QA-22 as part of the toolbar's layout work
rather than as a separate repaint.

---

### Observed, not graded
The owner describes the main dashboard as the toolbar's default home and
the Study workspace as requiring a manual move. That is accurate and it
is a direct consequence of QA-24 — not a design decision. **Once QA-24 is
fixed, confirm whether the described behaviour disappears on its own
before treating the journey as a separate usability finding.**

### QA-21 · Button target size — NOT MEASURED
**Severity: unknown. Deliberately ungraded.**
WCAG 2.2 **2.5.8 Target Size (Minimum)** is 24×24 CSS px at AA;
**2.5.5 Enhanced** is 44×44 at AAA. The shell's buttons use
`padx=14, pady=6` with 11pt text, which *arithmetic* puts near 27px tall
— probably passing AA, probably failing AAA.

**That is an estimate from padding, not a measurement, and it is not
good enough to log as a finding.** The real figure comes from
`winfo_height()` / `winfo_width()` on live buttons, which needs the
application running and is therefore a task for the fix phase, not the
sweep. Recorded as an open measurement so it is not quietly forgotten,
and explicitly NOT given a severity.

## Areas still to walk

- [x] **Study Notes** — QA-11, QA-12; **PASSES** the §3 acceptance bar
      (and supplies the control group that proves QA-05)
- [x] **AI Chat** — QA-13; **PASSES** the §3 acceptance bar
      (live-tested with the Message in a Bottle document, 2026-12-02)
- [x] **Topics** — QA-01, ~~QA-02~~, QA-04, QA-05, QA-06, QA-07, QA-09
      WALKED and FUNCTIONAL, but does **NOT** pass the §3 bar: he can file
      a note and cannot read it back without the slider (QA-05). Six open,
      three of them HIGH. Re-tested in the field on `b24d9d3` 2026-12-02.
- [x] **Library** — **PASSES**; three file formats proven to render;
      **CONFIRMS QA-23 as silence-only** — *partially touched:* QA-08, QA-10
      (reader context menu only; the tab itself is NOT walked)
- [x] **Glossary** — **PASSES** the §3 bar; QA-14 (one unverified
      extraction); supplies a THIRD wrap control group for QA-05
- [x] **Commentary** — **PASSES** the §3 bar; QA-15 (a dead
      horizontal scrollbar); supplies a FOURTH wrap control group
- [x] **Journal** — **PASSES** the §3 bar; QA-16 (a preview it
      computes and cannot show); FIFTH wrap control group
- [x] **Matrix** — **PASSES** the §3 bar; QA-17 (a subtitle that
      names the wrong quadrant) — the owner's screenshots found it
- [x] **Planner** — **PASSES** the §3 bar; QA-18 (no duplicate
      guard on insert); **CLOSES QA-04**; most-used surface in the app
- [x] **Card Grid** — **PASSES** the §3 bar; QA-19 (**green means two
      different things in one app**) — the owner's question found it
- [ ] Review
- [x] **Floating toolbar** — **WALKED**; QA-24 (the only real CODE
      defect in the sweep) and QA-25 (undocked window too small) (Add / Save / Delete, Tour, Undock)
      — *partially touched:* QA-03 (label overflow)

## When the sweep closes

1. Fix in one batch, severity order: HIGH, then MEDIUM, then the LOW family.
2. A guard test per defect, per shop law — a fix with no gate drifts back.
3. **Re-sweep the areas that were fixed.** A fix is a new build.
4. Record the closing build hash here.
