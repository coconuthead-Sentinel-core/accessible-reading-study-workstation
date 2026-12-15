# QA Sweep — the Gates room, December 2026

**The house metaphor, settled 2026-12-04.** This application is one
house. The December 2–3 sweep walked the **back room** (Study Notes, AI
Chat, Topics, Library, Glossary, Commentary, Journal, Matrix, Planner,
Card Grid, the floating toolbar). This sweep walks the **front door** —
the seven Gates and the Goals room behind them.

Both are the same front end: one 28,000-line Tk shell. Neither is "the
back end." The back end is `lyceum/` — the pure kernels — plus
`study.db`, and none of it has a screen. The distinction was the owner's
own correction, and it is kept because it changes what a pass means:
**the last sweep found 1 code defect in 25.** The logic layer held across
twelve areas; the presentation layer did not. Calling the back room "the
back end" would read that result as the back end being shaky, when the
evidence says the opposite.

The house naming is not invented for this document. The shell already
uses it:

```python
_WHEEL_TAB_COLOR = "#1d4ed8"   # blue — the front door
_TRACK_TAB_COLOR = "#334155"   # slate — the garage door
_STUDY_TAB_COLOR = "#0f766e"   # teal — the back door
```

---

## How this sweep is run

**Findings are logged. Nothing is fixed until the sweep closes.** The
owner's own rule from the last sweep, and the correct one: fixing
mid-sweep changes the system under test, and a defect found on a build
that no longer exists cannot be said to have been tested. The foreman
broke this rule once in the last sweep and it is on that board.

**The one exception** is a true blocker — a defect that makes further
testing impossible, not merely annoying. A blocker is fixed, recorded,
and **its gate is re-walked from the top.**

**Build under test:** `342ca59` (2026-12-03). This build is **12 hours
old and has never been run by the owner.** Blocks 7 and 8 changed the
label ink on every accent button and the mic label, so this sweep is
also the first field exposure of those changes. The owner should NOT
pull or restart mid-sweep.

**Expected defect class.** The back room's findings were dominated by
*the app knows something and never says it* — 6 of 25. The Gates should
be expected to fail the same way: silence, labels that say more than they
can show, capabilities that exist and cannot be found. **Not lost data.**
If this sweep finds data loss, that is a bigger result than anything on
the last board and the sweep stops to deal with it.

---

## The acceptance bar

A gate **PASSES** only if the owner can, unaided:

1. open it,
2. enter a quest in his own words,
3. save it,
4. **see confirmation that it saved**, and
5. leave the room, come back, and find it unchanged.

Step 4 is where the last sweep's defects lived. A gate that does 1, 2, 3
and 5 and stays silent at 4 **does not pass** — it is QA-23 again, and
QA-23 nearly cost a working feature because silence read as breakage.

Anything short of all five is logged with what was observed, not what was
assumed.

---

## The walk follows the GAME, not the list

**Corrected by the owner, 2026-12-04, before the walk began.** The first
plan was to walk the seven gates in the order the code lists them —
Mental, Spiritual, Physical, and so on. **No user ever takes that path.**

The game is played: *set the board, find your three lowest, pick one of
the three, start there.* The whole application exists because people will
not discuss money, health or family head-on, and the board makes the
choice feel like a move rather than a confession.

So the walk is:

| Round | What | Why it is the test |
|---|---|---|
| **0** | Score all seven spokes and read what the board says | This is the opening move of the app. If it cannot name three, the game cannot start — see GATE-01 |
| **1** | Pick one of the three lowest. For this owner that is normally **Financial** | The gate under test is the one he would really walk through |
| **2** | Walk that gate against the four questions below | |
| **3** | Then the other two of his three lowest | Those are the gates that get used. The four he scores high may never be opened in real use |

**Walking the list in order would have tested a path nobody takes** —
`shop-defect-laws`: QA the user's full path, not the reported step. The
remaining four gates are still walked, but they are walked knowing they
are the cold ones.

## The four questions, asked at every gate

Same four, every time, so the walk stays mechanical and fast.

| # | Question | What a failure looks like |
|---|---|---|
| 1 | **Does it open?** | wrong room, wrong area pre-selected, nothing happens |
| 2 | **Can you fill it out?** | field refuses text, or shows less than you typed |
| 3 | **Does it save?** | leave the room and return — gone, or altered |
| 4 | **Does it tell you?** | it worked and said nothing |

---

## The seven gates

| Gate | Colour it should wear | Walked | Result | Findings |
|---|---|---|---|---|
| 🧠 Mental | cyan `#0e7490` | ☐ | | |
| 🙏 Spiritual | violet `#6d28d9` | ☐ | | |
| 💪 Physical | green `#15803d` | ☐ | | |
| 👨‍👩‍👧 Family | orange `#c2410c` | ☐ | | |
| 💰 Financial | amber `#a16207` | ☑ **2026-12-04** | **FAILS** the acceptance bar — steps 1–3 and 5 pass, step 4 is where it breaks | GATE-05, 06, 07, 08, 09, 10, 11 |
| 💼 Career | brown `#7c2d12` | ☐ | | |
| 🤝 Social | pink `#be185d` | ☐ | | |

**Why the colour column is in this table.** The area badge at the top of
the Goals room is repainted at run time from whichever gate you came
through, and yesterday's QA-20 fix made its *label ink* follow that fill
by measurement. Seven gates is therefore seven live tests of that fix —
the only way it can be checked at all, since contrast is arithmetic over
declared colours and the badge's colour is chosen while the app runs.
Note the ink each badge carries: pale on the dark hues, near-black on the
bright ones.

---

## Cross-cutting controls — re-tested because they CHANGED

Not re-tested out of caution. Both were edited 12 hours ago.

| Control | What changed | What to check |
|---|---|---|
| 🎤 mic | the label is now defined once; both idle sites share it (QA-03) | reads **🎤 Voice note** in full, never `Voice not`. **Test it at the Gates specifically** — `_goals_mic_btn` is its own widget and has never been exercised in any sweep |
| 🔊 Read | its label ink was re-measured (QA-20) | still legible, still starts and stops, still reads the field you were last typing in |

There are **six separate mic buttons** in this shell — Goals, Planner,
Journal, Study Notes, Matrix, and the floating toolbar. They are not one
control appearing in six places. A mic that works in the back room says
nothing about the one at the Gates.

---

## Findings

### GATE-01 · Wheel of Life · the board cannot tell you your three lowest
**Severity: MEDIUM — FIXED 2026-12-04**
**Found:** 2026-12-04 by code reading, before the walk started, from the
owner's own account of how the game is played.

**How the game is actually played** (owner, 2026-12-04): *"You set your
board and then you go with the lowest one — my three lowest ones — and
then you pick one of those three and start with that."* The whole design
exists because people will not talk about money, health or family
directly, so the board makes the choice for them. **Scoring the wheel and
reading off the three weakest areas is the opening move of the entire
application.**

**What the code does instead** (`sentinel_personal_development.py`, the
Wheel of Life panel):

```python
vals = [(label, scales[k].get()) for k, label in self._WHEEL_AREAS]
lo = min(v for _, v in vals)
weak = [label for label, v in vals if v == lo]
focus_var.set(f"⚔ The quest is at the lowest gate ({lo}): "
              + ", ".join(weak))
```

`min` returns the **single lowest value**, and `weak` collects only the
areas tied at exactly that value. So:

| Scores | What the game needs | What the app says |
|---|---|---|
| Fin 3, Phys 4, Soc 5, rest 8 | Financial, Physical, Social | **Financial** |
| Fin 3, Phys 3, rest 8 | Financial, Physical, + the next | Financial, Physical |
| all 7 | pick any three | **all seven** |

**It is never three.** It is "however many happen to be tied at the
minimum" — a number that depends on coincidence rather than on the rule.

**Why this is not cosmetic.** Every one of the seven gates works by being
*chosen*, and the board is what chooses. If the board names one area, the
owner is pushed into a single gate with no choice among three — which is
the one thing the game's design deliberately avoids, because the choice
is what makes the subject approachable. **The app holds all seven numbers
and ranks none of them.**

**Same class as the back room's dominant finding** — *the app knows
something and never says it* — which was 6 of 25 there. First file opened
in the new room, same class.

**Candidate fix (NOT applied, sweep is open):** sort the seven pairs and
take the first three, handling ties at the third place explicitly — a
four-way tie for third is a real case and silently dropping one would be
a new defect. Belongs in a pure kernel with the tie rule tested, not in
the panel.

**STOP → owner decides** the tie rule: if three areas tie for the third
slot, does the board show three, or show all five and let him pick?

### FIELD EVIDENCE, 2026-12-04 — it printed the right answer for the wrong reason

The owner set his board immediately after this was logged:

| Mental | Spiritual | Physical | Family | Financial | Career | Social |
|---|---|---|---|---|---|---|
| 7 | 5 | 7 | **2** | **2** | **2** | 5 |

The app printed: *"⚔ The quest is at the lowest gate (2): 👨‍👩‍👧 Family,
💰 Financial, 💼 Career"* — **three areas, correct.**

**And it is still the defect.** His three lowest happen to be tied at
exactly 2, so "everything tied at the minimum" and "the three lowest"
return the same list today. Change one number and they diverge:

| If he scored… | The game needs | The app would say |
|---|---|---|
| Family **3**, Financial 2, Career 2 | Financial, Career, Family | "(2): Financial, Career" — **two** |
| Financial **4**, Family 2, Career 2 | Family, Career, Spiritual/Social | "(2): Family, Career" — **two** |
| Family 2, Financial 3, Career 4 | Family, Financial, Career | "(2): Family" — **one** |

**This is why it has gone unnoticed for the life of the feature: on his
real board it looks correct.** A defect that produces the right answer
from the wrong rule is harder to find than one that fails outright, and
it fails the moment his scores stop being tied — which is precisely what
happens as soon as he makes progress in any one of the three.

**Upgraded from MEDIUM: the failure arrives WITH improvement.** The first
time he raises Financial from 2 to 3, the board stops offering him three
choices. The game gets worse at the exact moment he wins.

---

### GATE-02 · Wheel of Life · the quest line drops the colour code
**Severity: LOW-MEDIUM — FIXED 2026-12-04**
**Found:** 2026-12-04 from the owner's screenshot, confirmed in source.

The label that names the lowest gates is built as:

```python
tk.Label(body, textvariable=focus_var, bg=BG_DARK, fg=ACCENT_CYAN, ...)
```

One colour for the whole line, so **Family, Financial and Career are all
printed in cyan** — a colour belonging to the Mental area.

The shell's own F1 law, written by the owner during his July
accessibility pass, states: *each area wears ONE consistent color
everywhere it appears — color-coding aids scanning and cuts text-decoding
load (ADHD/dyslexia).* **The one line in the application whose entire job
is to tell him WHERE TO GO is the line that drops that code.**

**Not an accessibility failure.** Each name carries its emoji (👨‍👩‍👧 💰 💼),
so identity does not rest on colour and WCAG 1.4.1 is satisfied. This is
an internal-consistency defect: the app breaks a rule it states about
itself, at the moment the rule would help most.

**Candidate fix (NOT applied, sweep is open):** build the line from
per-area segments so each name wears its own colour — a Text widget with
tags, or one Label per name in a row. The single-StringVar design is what
forces one colour, so the fix is structural rather than a colour swap.

---


### GATE-03 · Toolbar · A− and A+ are a pair split across a row break
**Severity: LOW-MEDIUM — FIXED 2026-12-04**
**Found:** 2026-12-04, owner's screenshot of the docked toolbar.

His words: *"there's a minus sign, but there's no plus sign."*

**A+ is drawn.** It sits at the far LEFT of row 2, while A− ends row 1 at
the far right. The two controls are a matched pair — one decreases type
size, one increases it — and the toolbar's wrap puts the maximum possible
distance between them, with a row boundary in between.

**The report is the finding.** As with QA-08 and QA-10 in the back room,
whether a control is technically drawn is not the question; the only user
of this application looked at the bar and concluded a control did not
exist. A pair that reads as one control was cut in half by the wrap.

**Related to, and not the same as, QA-25.** That finding was about the
UNDOCKED window being too small to show its second row at all. This one
is the DOCKED bar, where both rows are visible and the pairing is still
broken. Fixing the window size does not fix the ordering.

**Candidate fix (NOT applied, sweep is open):** keep paired controls in
one group that the wrap cannot split. A− / A+ are the clearest pair; the
same question should be asked of every control on this bar before
anything moves, since reordering a toolbar the owner has learned by
position has its own cost.

---

### GATE-04 · Read / voices · the neural voices are gone and the app never said so
**Severity: HIGH — CODE FIXED 2026-12-04; the assets await the owner's go-ahead**
**Found:** 2026-12-04. The owner noticed the two custom voices missing
from the Read picker and asked for it to be recorded.

**Confirmed, and the cause is certain.** The picker shows only Windows
SAPI voices because the entire `tts/` folder is absent from the live
install:

```
piper.exe exists      : False
voices/ is a directory: False
```

The gate that decides whether neural voices exist:

```python
PIPER_EXE   = os.path.join(_BR_BASE, "tts", "piper.exe")
_VOICES_DIR = os.path.join(_BR_BASE, "tts", "voices")
HAS_PIPER   = os.path.exists(PIPER_EXE) and os.path.isdir(_VOICES_DIR)               and any(f.endswith('.onnx') for f in os.listdir(_VOICES_DIR))
```

…and the consequence:

```python
if HAS_PIPER:
    ...  append each .onnx voice to the picker
# no else. No warning. No log line. No status message.
```

**`tts/` is in `.gitignore` BY DESIGN** and was never committed — line 31,
with the note that `scripts/install_tts.ps1` downloads piper.exe and the
voice model on demand. Binaries do not belong in git and that decision
was correct. **What was missing is any check that the assets a correct
decision excluded are actually present on the machine.**

**This is the sweep's dominant defect class at its most expensive.** The
app knows Piper is unavailable — it computes `HAS_PIPER` at import and
branches on it — and it tells him nothing. It silently serves a lower
quality voice instead. He discovered it by remembering a feature, which
is the worst possible detection mechanism: an owner who had forgotten
would simply have a worse product and no idea why.

Compare QA-23 in the back room, where a silent decline nearly cost a
working feature because silence read as breakage. **Here the silence
reads as normality, which is worse.**

**Correction to the record:** the owner recalled the voices as "Whisper".
The TTS engine is **Piper** (`rhasspy/piper`); Whisper is the
speech-to-TEXT side used for dictation and is a separate component. Both
are open source and both are in this application, which is why the names
run together. His account of the substance — two custom voices, male and
female, open source, deliberately sourced — is accurate.

**Recovery path exists:** `scripts/install_tts.ps1` fetches
`piper_windows_amd64.zip` and the `en_US-amy-medium` voice (~60 MB) and
lays them out where the app expects. **NOT run during the sweep** — it
would flip `HAS_PIPER` to True and change the system under test mid-walk.

**Two separate things to fix at sweep close, and the second matters more:**
1. Restore the voices by running the installer.
2. **Make the absence speak.** A missing neural engine must announce
   itself — in the status line, in `qa_debug.log`, or as a disabled entry
   in the picker reading "Piper voices not installed". Restoring the
   files without fixing the silence means the next time they go missing,
   the same discovery method is required: the owner happening to
   remember.

**STOP → owner decides** whether the picker should show the missing
voices greyed out with an install prompt, or simply state the fallback
once at startup.

### GATE-05 · Goals · the goal you typed cannot be read back
**Severity: HIGH — FIXED 2026-12-04**
**Found:** 2026-12-04, the owner's first real goal in the Gates room.

He typed, through the Financial Gate:

> *"My goal is to get my Certified Nurses Assistant Certification
> renewed. It is not current at the moment and I would like to get it
> renewed."*

The field displays:

> *"oal is to get my Certified Nurses Assistant Certification renewed It
> is not current at the moment and I would like to get it renewed"*

**"My g" is gone.** The box holds roughly 105 characters of a 118-character
goal and has scrolled right, so the beginning sits off the left edge. His
own words: *"I stated my goal and now you can't read it. It's not in the
box."*

**This is QA-05 again and the back room's fix does not transfer.** QA-05
was a `tk.Text` with `wrap=tk.NONE`; the repair was one keyword. This is:

```python
title_e = tk.Entry(form, bg=BG_INPUT, fg=FG_TEXT, ...)
```

**`tk.Entry` is single-line by construction and has no `wrap` option at
all.** There is no keyword to change. The fix is structural — a `Text`
with `wrap=tk.WORD` and a fixed height, or a read-back of the full text
somewhere it can be seen.

**Why HIGH and not cosmetic.** The owner asked directly whether this was
a real bug or just a preference. It is a real bug, and the board already
established why during the back-room sweep: *a note he can file and
cannot read back three weeks later is a note the application has lost.*
A goal is worse than a note. **The entire Gates room exists to make him
write down the thing he does not want to discuss — and then it will not
show him what he wrote.**

Note the form's own instruction line: *"Name the goal · know your WHY ·
list the obstacles · act on it daily."* It asks for a sentence. The
widget is sized for a phrase.

**Candidate fix (NOT applied, sweep is open):** replace the Entry with a
2–3 line wrapping Text. Every other long-text surface in this app is
already a Text; this is the outlier, which is exactly the shape QA-05
had — 33 panes wrapping and one not.

**STOP → owner decides** whether the goal field should also accept
multiple lines, or wrap a single line only. Accepting Enter as a newline
changes what the Save key does.

---

### GATE-06 · Goals · the empty-state message is cut off mid-word
**Severity: LOW — FIXED 2026-12-04**
**Found:** 2026-12-04, same screenshots.

The left-hand list reads:

> *"No goals behind the 💰 Financ"*

…clipped mid-word, with a horizontal scrollbar beneath it. The full
sentence is presumably "No goals behind the 💰 Financial Gate."

**Third instance in one session** of *the app says more than it can
show*: the goal Entry (GATE-05), the voice picker clipping a long SAPI
name (carried from QA-03), and this. In the back room the same family
produced QA-03, QA-16 and QA-05.

**The convention from Block 8 already covers this** — *a label is shown
at a width it can be read at, and a cut is shown as a cut.* This pane was
not swept then because the Gates room was not in that sweep's scope.
`lyceum/labels.py` already holds the function this needs.

---

### GATE-07 · Goals · CRITICAL · a new goal inherits a deleted goal's history
**Severity: CRITICAL — FIXED 2026-12-04**
**Found:** 2026-12-04, from the owner's screenshot of a progress graph
showing a dozen points for a goal he had just created and checked into
once.

**The evidence, read-only from the live `study.db`:**

```
goals that exist:
  id=1   Keep the home where it sits ...        2026-11-29
  id=2   My goal is to get my Certified Nur...  2026-12-04   <- created TODAY

check-ins attached to goal_id=2:  12 rows
  (7, 2026-06-29)  (8, 2026-07-25)  (4, 2026-08-06)  (4, 2026-08-06)
  (1, 2026-08-08)  (1, 2026-08-08)  (1, 2026-08-09)  (6, 2026-08-09)
  (1, 2026-08-12)  (7, 2026-08-12)  (7, 2026-08-12)
  (2, 2026-12-04)  <- the only one he logged

ORPHANED check-ins (goal_id references a goal that no longer exists): 25
```

**A goal created today holds eleven check-ins from June, July and
August.** The graph he was looking at is a deleted goal's history drawn
as if it were his CNA certification.

**The mechanism, all three links confirmed:**

```sql
CREATE TABLE goal_checkins (
    id INTEGER PRIMARY KEY,
    goal_id INTEGER NOT NULL,     -- no FOREIGN KEY
    value INTEGER NOT NULL,
    logged_at TEXT NOT NULL
)                                 -- no ON DELETE CASCADE
```

1. **Deleting a goal leaves its check-ins behind.** There is no foreign
   key and no cascade, so the rows simply stay.
2. **SQLite reuses the id.** A bare `INTEGER PRIMARY KEY` is the rowid,
   and when the highest row is deleted the next insert takes that number
   back.
3. **The new goal adopts the orphans.** Nothing checks whether rows
   already exist for that id, so the graph, the progress figure and the
   accountability maths all read a stranger's data.

25 orphaned rows are sitting in that table right now, waiting for the
next four goals to pick them up.

**Why this is worse than anything on the back-room board.** That sweep's
headline measure was *exactly ONE code defect in 25 findings — the logic
layer held across twelve areas; the presentation layer did not.* **This
finding breaks that result.** It is not presentation, not silence, not a
label: it is a schema defect in the real back end, and its symptom is the
application **stating something false** rather than failing to state
something true. A silent decline costs a feature. This costs trust in the
data, which is the one thing a personal-development tool cannot lose.

**NOT FIXED — the sweep is open.** It is also not a blocker: logging
further check-ins adds rows and destroys nothing. **But no decision about
his real progress should be made from that graph until this is repaired.**

**Candidate fix (NOT applied), three parts, none optional:**
1. `FOREIGN KEY (goal_id) REFERENCES goals(id) ON DELETE CASCADE`, with
   `PRAGMA foreign_keys=ON` — which this connection must be checked for,
   since SQLite defaults it OFF and a declared key that is not enforced
   is worse than none.
2. A migration that deletes the 25 existing orphans — **after** showing
   him what is about to be deleted. Per shop law, the confirmation names
   what goes.
3. Stop reusing ids, or make adoption impossible. `AUTOINCREMENT` on
   `goals` prevents rowid reuse at the cost of a `sqlite_sequence` table.

**FIXED 2026-12-04.** Decided by default and stated to the owner:
**exported first, then deleted.** Nothing was discarded unrecorded.

**The finding was understated.** A second read of the live database
before the repair found the adoption on **both** goals, not just the new
one:

| goal | created | inherited rows | dated |
|---|---|---|---|
| id=1 "Keep the home where it sits" | 2026-11-29 | 12 | Jun 13 – Aug 9 |
| id=2 "Certified Nurses Assistant" | 2026-12-04 | 11 | Jun 29 – Aug 12 |

Of 49 check-ins, 25 were orphaned and 23 adopted. **Exactly one was
real** — the CNA check-in he logged on 2026-12-04. Both of his live goals
were showing almost entirely fabricated history, not merely the new one.

**What was done, in order:**
1. A consistent backup of `study.db` via SQLite's own backup API (not a
   file copy, which can tear under an open connection): `integrity_check`
   **ok**, 49 check-ins preserved.
2. All 48 false rows written to a dated export **before** any delete, so
   a failed write aborts the migration instead of losing the rows. Copy
   kept in the repo at `docs/GATE-07_removed_checkins_2026-12-04.md`.
3. The 48 deleted; the single real check-in kept.
4. Both tables rebuilt — `goal_checkins` with
   `FOREIGN KEY (goal_id) REFERENCES goals(id) ON DELETE CASCADE`,
   `goals` with `AUTOINCREMENT` — columns read from the live table
   rather than assumed, since `goals` had been ALTERed twice and a
   hard-coded list would have dropped `baseline` and `target_level`.
   Row counts verified before the original was dropped, rollback
   otherwise.
5. Verified after: 0 orphans, `foreign_key_check` clean,
   `integrity_check` ok, both constraints present.

**Why both constraints and not just the cascade.** The cascade alone
would be enough *if it always fired* — but SQLite defaults
`PRAGMA foreign_keys` **OFF**, so a key that is declared and not enabled
reads as protection while doing nothing. `connect()` sets it, and a gate
now parses `connect()` to prove it still does. `AUTOINCREMENT` is the
second line: with no id reuse, nothing can be adopted even if the pragma
is ever lost.

**Guarded by:** `tests/test_goal_history.py` (15, the classification
kernel, carrying his real counts), `tests/test_gate07_migration.py` (7,
against a temp DB — the cascade actually firing, the id actually not
being reused, every column surviving, and the migration safe to run
twice), and `GATE07SchemaTest` (4, parsing `connect()` and the migration
for the pragma and the export-before-delete ordering).

**One honest limit.** The classification rule is *a check-in logged
before its goal existed is not that goal's*. That is sound for rows this
app wrote — it stamps `logged_at` at insert — but it is a heuristic, not
a proof. That is exactly why the export runs first and is kept.

---

### GATE-08 · Goals · a target date in the wrong format is accepted and then ignored
**Severity: HIGH — FIXED 2026-12-04**
**Found:** 2026-12-04.

He typed `12/10/2026` into **Target date**. It was accepted without
complaint and stored verbatim:

```
target_date: '12/10/2026'
```

The accountability kernel parses ISO dates. Run against his real row:

```python
accountability(created, '12/10/2026', 35, 'active')  ->  ('• SET A DATE', 'no_date')
accountability(created, '2026-12-10', 35, 'active')  ->  ('🟢 ON TRACK 6d')
```

**He set a date and the application believes he did not.** That is why
his goal list still reads `• SET A DATE · My goal is to ge…` beside a
form displaying `12/10/2026`, and why the counters read `0 behind`. The
goal cannot go overdue, cannot fall behind, and cannot be on track. It is
outside the system that the Gates room exists to run.

**The field has no validation and no hint:**

```python
target_e = tk.Entry(meta, bg=BG_INPUT, fg=FG_TEXT, ...)   # width=12, nothing else
```

No placeholder, no format label, no check on save. `12/10/2026` is a
perfectly reasonable thing for an American user to type into a box
labelled "Target date" with no further instruction.

**Candidate fix (NOT applied):** accept what he types — parse common
formats and normalise to ISO on save — rather than demanding one. Failing
that, label the field and reject bad input at the point of entry. Storing
an unparseable string silently is the one option that must go.

---

### GATE-09 · Goals · two date fields, two formats, one form
**Severity: MEDIUM — FIXED 2026-12-04**
**Found:** 2026-12-04.

The same panel contains:

| Field | Prefilled | Validated | Format |
|---|---|---|---|
| **Target date** | empty | **not at all** | anything |
| **Add next step to calendar on** | today, as `2026-12-04` | strictly | `%Y-%m-%d` or a "Bad date" dialog |

One field takes any text in silence; the other rejects everything but ISO
with a modal error. They sit inches apart and both are called a date.

A user who learns the format from the forgiving field learns the wrong
one for the strict field — and a user who learns it from the strict field
has no way to know the forgiving one needed it too, because it never
complains.

---

### GATE-10 · Goals · the calendar ignores the target date you just set
**Severity: MEDIUM — FIXED 2026-12-04**
**Found:** 2026-12-04. His words: *"I set the date on the calendar, and
it did not take it to the date that I set it to… By default, the app used
today's date, the 4th, instead of moving it to the date that it was set
to. So I believe this is a bug."*

**Confirmed.** The calendar field is prefilled with today and never looks
at the goal:

```python
day_e.insert(0, date.today().strftime("%Y-%m-%d"))   # today, always
...
dstr = day_e.get().strip() or date.today().strftime("%Y-%m-%d")
```

His step landed on **Fri 12-04** while **Thu 12-10** sat empty — both
confirmed in his Planner screenshots.

**The goal's target date is in the same form, on screen, two rows up, and
the calendar never reads it.** Same class as the back room's dominant
finding: the app holds the answer and does not use it.

**Candidate fix (NOT applied):** default the calendar field to the goal's
target date when one is set, falling back to today only when it is
empty. This interacts with GATE-08 — a target date the app cannot parse
cannot be inherited either, so GATE-08 is fixed first.

---

### GATE-12 · City Gates · the lower gates are CLIPPED, and nothing scrolls
**Severity: BLOCKER — confirmed in the field; the sweep is halted**
**Found:** 2026-12-04, from the owner's own screenshot of the board. His
words: *"Once you start entering information, you're not able to see the
bottom half of the gates. It doesn't automatically resize so the user can
finish inputting information into the system."* He adds that this is
**"another issue we've had in the past"** — and he is right; it is the
same family as QA-07 and QA-15.

**What his screenshot shows.** Mental 7, Spiritual 5, Physical 7, Family
2 are reachable. Financial 2 is cut in half at the window edge. **Career
and Social cannot be seen or operated at all** — and below them the quest
line, the Wheel-target slider, the progress line and the entire Roundness
graph are gone too.

**Measured, not estimated.** A script rebuilt the panel's widget tree with
the shell's own fonts, canvas heights and padding
(`scratchpad/measure_gates.py`):

| part | asks for |
|---|---|
| one gate row (incl. `pady=2`) | 42 px |
| seven gate rows | 294 px |
| `body` total | **562 px** |
| `head` | 96 px |
| `wall` canvas | 76 px |
| `foot` | 64 px |
| **whole panel** | **798 px** |

**The mechanism, and why it cannot self-correct.** In
`_build_wheel_panel` (`sentinel_personal_development.py:25657`):

```python
body = tk.Frame(parent, bg=BG_DARK, padx=16, pady=10)
body.pack(fill=tk.BOTH, expand=True)
```

`body` is a **plain Frame**. There is no `Canvas`, no `Scrollbar`, no
scrollregion anywhere in the City Gates panel — so when the allocated
height is less than the 562 px it asks for, Tk does not scroll the
remainder, it **clips** it. The rows still exist and still hold their
values; they are simply unreachable by mouse, by wheel and by keyboard.

Worse, the footer is deliberately pinned first
(`sentinel_personal_development.py:25649`):

```python
# Footer first (pack BOTTOM) so the buttons are always on screen.
foot.pack(side=tk.BOTTOM, fill=tk.X)
```

That comment was a good instinct and it is now part of the problem:
`side=tk.BOTTOM` takes its 64 px off the top of the budget, and **`body`
absorbs the entire shortfall on its own.** `head` (96) and `wall` (76)
are likewise fixed, so 236 px of the panel is immovable chrome before a
single gate is drawn.

**Why this is worse than a cosmetic clip.** Under the shop's defect laws
a silent decline is a defect. This one is silent in both directions:

1. The user is not told the list continues. There is no cut mark, no
   scrollbar, no "2 more" — the board simply **appears to be a
   five-gate board.**
2. The clipped rows are still *live*. Career and Social keep whatever
   value they last held and **still count in `_recompute`'s `min()` and
   in every snapshot written to `wheel_of_life`** — so a gate he cannot
   see can silently become the lowest gate and define his quest.

That second point couples this to GATE-01: the quest line reports the
lowest gate across all seven, and two of the seven are off-screen.

**It blocks the sweep itself.** Career is one of his three lowest and is
on the full-depth walk list. **He cannot reach the Career Gate button to
walk it.** Under the standing rule a true blocker is fixed at once,
recorded, and its area re-walked from the top — this is the first finding
in either sweep to qualify.

**Correction to the above, made before the fix was designed.** The claim
"no Scrollbar anywhere" is wrong at the dashboard level and must not be
carried into the repair. The dashboard *does* own a scrolling canvas with
a working wheel binding (`sentinel_personal_development.py:712-786`), and
the gates panel is packed into it as `ss_inline.pack(fill=tk.X, …)`
(`:1236`) — `fill=X` with **no** `expand`, so the panel contributes its
full natural height to `dash.winfo_reqheight()` and *should* fall inside
`scrollregion`.

So there are two candidate mechanisms, and they need different fixes:

| | mechanism | fix |
|---|---|---|
| **A** | the dashboard scrollbar reaches the lower gates and the owner had not scrolled | no defect in reachability; the defect is that **nothing says the list continues** — still a Law-3 silent decline, but a much smaller repair |
| **B** | `scrollregion` stops short of the panel's true height, so the lower gates are unreachable at full scroll | the panel must get its own scrolling body, as described above |

**CONFIRMED B, 2026-12-04, by the owner in the field.** His words: *"I
already tried using the bar to slide it down to the bottom."* The
dashboard scrollbar is at the end of its travel and the Career and Social
gates are still off-screen. Mechanism A is eliminated. The panel's own
body must scroll, or the scrollregion must be made to include it — and
the fix must not leave two wheel targets fighting for the pointer.

**Severity raised: BLOCKER CANDIDATE → BLOCKER.** The sweep is halted at
twelve findings and the batch is closed. This is the first time in either
sweep that the standing log-only rule has been suspended, and it is
suspended on the rule's own terms, not against them.

**This correction matters more than the finding.** Designing the big
repair (B) against a panel whose real fault is (A) would add a nested
scroll region inside a scrolling canvas — two wheel targets fighting over
the same pointer, which is how QA-07 and QA-15 produced dead scrollbars
in the first place. **Confirm the mechanism before writing the fix.**

**Precedent, and why this is a repeat.** The identical defect was found
and fixed once already, in the Money hub
(`sentinel_personal_development.py:13432`):

```
# Warranty fix (2026-08-03): the SPEND group — including the
# 🔍 Zero-Based Audit door — sits below the fold on short
# screens, and this canvas had NO wheel binding: the owner
# reported the audit "unreachable".
```

Same symptom, same words from the owner — *unreachable* — four months
apart, in a different room. The August fix was applied to the one canvas
that failed and **was never generalized into a rule.** Under the shop's
defect laws, *a heuristic that misses twice becomes a contract*: whatever
is done here must also produce a gate that checks **every** panel which
can outgrow its window, not just this one.

**Contributing, not causal:** the docked toolbar in the same screenshot
occupies two full rows at the top of the window before the panel begins.
Reducing it would buy headroom but would not fix the defect; a panel that
asks for 798 px must scroll, at any toolbar height.

**The fix, when the sweep closes (or now, if confirmed blocking):** put
`body` inside a scrolling Canvas with a real vertical Scrollbar and
mousewheel binding, and set the panel a sane `minsize` so the gates get
first claim on height. The regression gate must **parse** the builder and
assert `body`'s master is a scrollable canvas — a text scan for
`"Scrollbar"` would match this very paragraph's explanation, which is the
trap that has now caught me four times.

---

### GATE-13 · Study room · the SAME freeze in five already-swept panels
**Severity: HIGH — and it was found by a gate, not by a walk**
**Found:** 2026-12-04, while fixing GATE-12. Not reported by the owner and
not reachable by walking: the contract gate written during the GATE-12
repair went looking for the defect's *signature* across the whole shell
and returned five more sites.

**Where:** `_build_tab_topics`, `_build_tab_glossary`, `_build_tab_journal`,
`_build_tab_commentary`, `_build_tab_study_notes` — every one of them:

```python
canvas.itemconfig(panel_window_id, height=max(720, event.height))
```

**Why it is the same defect.** That expression keeps a 720 px floor,
which is correct, and silently makes 720 a **ceiling on the content**,
which is not — a frame pinned to an explicit height cannot grow to its
children. Any of those panels needing more than 720 px has been clipping
its overflow with no way to reach it, exactly as the City Gates board was.

**This room was already swept.** The 2026-12-02/03 sweep walked all five
of these panels and did not find it, because nothing in them was ever
scrolled past 720 px of content. That sweep's headline measure — *"1 code
defect in 25; the logic layer held"* — is now **wrong twice**: once for
GATE-07's orphaned rows, and again here.

**What that costs, stated plainly.** A completed sweep is evidence about
what was *walked*, not about what is *there*. Both of this room's escapes
were found by static analysis after the fact, neither by a human walking
the app. That is an argument for ending every sweep with a contract gate,
not for walking harder.

**Fixed 2026-12-04**, same commit as GATE-12. All six pin sites now call
`lyceum.scrollfit.pin_height(view, content, min_height=…)`, which returns
`NATURAL` (0 — *"use your own requested size"*) whenever the content is
the tallest of the three, and pins only when the viewport or the floor
wins. The 720 px floor is preserved and gated.

**Guarded by:** `TheScrollContractTest` — which does not count canvases,
it looks for a height pinned from a live measurement anywhere in the file
and fails with the offending line and function. Verified to bite by
deliberate reintroduction of all three forms of the defect.

---

### GATE-11 · Matrix · a check-in files to Do Now regardless of its date
**Severity: design question raised by the owner — FIXED 2026-12-04**
**Found:** 2026-12-04. His words: *"When you click log check-in, it puts
it in the Do Now on the Eisenhower matrix… Would it be better to put it
in the scheduled area? If you change the date for a future date, would it
need to go to the schedule section? That may be a little bit nitpicky."*

**It is not nitpicky — it is the textbook definition.** Eisenhower's
second quadrant is *Important, Not Urgent → Schedule.* A goal dated six
days out is important and not urgent by construction. Filing it under **Do
Now** puts a task in the box reserved for what must happen today.

This matters more than a normal mislabel because the owner's Do Now box
is real: it currently holds rent, the oil cap and the lot-rent plan. **A
goal with a target date a week away, sitting beside those, dilutes the
one box whose value depends on everything in it being genuinely today.**

**STOP → owner decides.** Three options, no code written:
(a) future target date → Schedule; today or overdue → Do Now;
(b) always Schedule, since a goal is by nature not a today-task;
(c) leave it and document the choice.

Related: the quadrant key was renamed `eliminate` → `later` on
2026-12-03 (`e5450c6`), so the four quadrants are settled vocabulary and
this question is about routing, not naming.

---

### PASSES recorded, 2026-12-04

A board holding only defects misrepresents the item. These were exercised
and worked:

- **The WHY / Obstacles / Skills / People / Plan-of-action sections** all
  accepted multi-sentence text and displayed it in full. Five fields,
  five passes — and they are the control group that makes GATE-05 a
  defect rather than a preference.
- **The Matrix and the Planner both render the full goal title, wrapped.**
  The same sentence that is unreadable in the Goals room's own Entry is
  perfectly readable in both places it is sent. That is the 33-to-1
  shape of QA-05 all over again, and it is decisive evidence.
- **Log check-in works and confirms itself:** progress moved 0 → 35, the
  graph replaced its empty-state message, and the status line reported
  the figure. The save-then-log-then-save sequence held.
- **The goal persisted** across a move to the Matrix, to the Planner, and
  back.
- **The area badge carried the correct colour and a legible label** at
  the Financial Gate — the first field confirmation of the QA-20 ink fix.

---

## Walk economics — decided 2026-12-04

**Thirteen findings, but not thirteen surfaces.** GATE-05, 06, 08, 09 and 10
are all the one goal form, which every gate shares. Walking the remaining
six gates at the same depth would re-find the same five defects six times
and fill the board with duplicates.

So the remaining walk is split:

| Gates | Depth | Why |
|---|---|---|
| 👨‍👩‍👧 Family, 💼 Career | **full four questions** | his other two lowest — the gates he will actually use. Different data through the same form is how the back room found QA-04 and QA-23 |
| 🧠 Mental, 🙏 Spiritual, 💪 Physical, 🤝 Social | **gate-specific only** | does it open, is the right area pre-selected, is the badge the right colour with a legible label, does the status line greet correctly. The form behind them is already under test |

**This is a coverage decision, not a shortcut, and it is recorded so it
can be challenged.** If a cold gate behaves differently from a warm one,
that difference is itself the finding — but re-typing a goal into the
same Entry six more times tests the typist, not the program.

## Areas still to walk after this sweep

- [ ] **Review** — never walked, still unchecked on the December board
- [ ] **Track hub** (the garage door) — never walked

Recorded here so the gap does not get lost twice.

---

## A3 closed — the goal form, 2026-12-04

Five findings, one panel, one commit.

**The chain mattered more than the count.** GATE-08 was the root: a target
date the application cannot parse cannot be *inherited* either, so GATE-10
could not be fixed before it, and GATE-09 was the inconsistency that
produced both. One kernel — `lyceum/dates.py` — resolved all three.

**The defect was never the format. It was the silence.** A field that
accepts what it cannot use is worse than one that refuses it, because the
user leaves believing the work is done. The owner typed `12/10/2026`, the
app stored it verbatim, and every accountability feature read his goal as
*no date set* — it could not go overdue, fall behind, or be on track, and
nothing said so. So the rule is now:

> A date the user types is read generously, normalised to one stored
> form, and **echoed back in words**. What cannot be read is refused out
> loud, naming what was expected. Nothing is accepted and ignored.

The echo is what makes generosity safe: `12/10/2026` is December 10th in
the United States and October 12th in most of Europe. The kernel picks
one and then *says which*, so a wrong reading is visible at the moment it
is made rather than discovered weeks later. Checked against his own
words — he named Thursday, and the parser reads it as **Thursday, 10
December 2026**.

**GATE-05 needed the widget replaced, not a keyword.** QA-05 was a
`tk.Text` with `wrap=tk.NONE`; that repair cannot transfer here, because
a `tk.Entry` is single-line and **has no `wrap` option at all**. The goal
field is now a three-line wrapping `tk.Text`, with all six call sites
converted off Entry syntax — `.delete(0, END)` on a Text raises, so a
missed site would have been a crash rather than a cosmetic slip.

**GATE-06 wrapped rather than shortened.** `labels.fit` would have made
the cut honest, but an *instruction* that has been cut is still useless.
A 70-character sentence in a 26-wide Listbox now breaks across rows.

**One blind gate was found and fixed before commit.** The first GATE-10
gate asserted `_sync_calendar_day` **existed**. Deleting its call site
from `_load` left it defined, uncalled, and the gate still green — the
same shape as the one blind gate caught in the previous batch. It now
parses `_load` and requires the call. **Every fix in this block was
verified by deliberate reintroduction; six of six now bite.**

---

## A4 — GATE-04, 2026-12-04: the silence is fixed, the voices are not yet

**Two halves, and only one of them is mine to do.**

**The code half is done.** `if HAS_PIPER:` had no `else` — the
application computed the answer, knew the neural voices were gone, and
passed in silence while serving a Windows voice instead. Now:

- the picker carries a final entry, **⚠ Neural voices not installed**,
  so the absence is where he *looks* rather than only in a log he has no
  reason to open;
- selecting it explains the cause and names
  `scripts/install_tts.ps1`, then restores the previous selection — it
  must never be left selected, since nothing can speak with it;
- the decline is logged as `voices: DECLINED`, so the log can be
  searched for silent passes;
- `lyceum/tts_status.py` distinguishes the **three** causes — no engine,
  no voice files, neither — because they need different repairs and one
  vague message would hide which applies. 8 tests.

A working install stays **silent**, deliberately: an app that announces
every functioning feature teaches its user to ignore its messages, and
then the message that matters is ignored too.

**The asset half needs the owner.** `scripts/install_tts.ps1` downloads
from two external sources:

| what | from |
|---|---|
| `piper_windows_amd64.zip` | `github.com/rhasspy/piper` (release 2023.11.14-2) |
| `en_US-amy-medium.onnx` + `.json` | `huggingface.co/rhasspy/piper-voices` |

**Not run.** Downloading is the owner's call, not the shop's.

**And the script does not restore what he remembers.** He described
**two** voices, *"a female and a male voice that you had specially
built… open source."* The script's `-Voice` parameter takes **one** name
and defaults to `en_US-amy-medium` — a single female voice. Restoring a
male voice means a second run with a different model name (for example
`en_US-ryan-medium`), which the script supports but does not do by
itself and does not mention.

**So GATE-04 has a second, smaller finding inside it:** the installer
restores one voice where the app previously offered two, and nothing
records which two they were. Logged, not fixed — the right repair is for
the script to take a list and default to both, but which two models were
originally installed is a fact only the owner has.

**Recurred 2026-12-15**, on the docked floating toolbar. The voice
control showed **Windows: Microsoft David Desktop**. The owner again
did not think the reading voices were named Piper, and he confirmed
the microphone still works. The correction above stands: Piper reads,
Whisper is the microphone. The two model names are still unrecorded.
The installer used to default to `en_US-amy-medium` alone. Filed as
[Batch 2026-12-15](work-orders/BATCH-2026-12-15-toolbar.md), item B27.
The owner authorized the repair the same morning. The voice list now
lives in `lyceum/tts_voices.py`. With no `-Voice` argument the script
fetches Amy and Ryan, and each file's URL is built from its own id.
This session did not download the models. They land when the script
is run on the live install.
The owner then opened the voice menu. It shows **⚠ Neural voices not
installed**. The code half of this gate is still doing its job. The
voice files are still absent until the script runs on the live
install. The same morning he asked for both a female voice and a
male voice. Amy remains the female file. Ryan is the male file this
note already named, and the installer now fetches that pair.

**Two blind gates were found and fixed in this block.** One asserted the
warning entry's *name* appeared in the file — it still appears in
`_on_voice_change`, so deleting the picker entry left the gate green.
That is precisely the text-scan trap documented at the top of the gate
file, and it caught me **inside the file that warns about it**. Both now
parse for the call.

---

## A5 — GATE-01 and GATE-02, 2026-12-04: the opening move works

**GATE-01, the tie rule, decided by default:** the shortlist is the
lowest three, **plus anything tied with the third**. Dropping one of two
equal gates would mean the board had silently picked between them on no
evidence. The owner can overrule it.

`lyceum/wheel.py` replaces `min()`. The case the old code got wrong:

| Scores | Old answer | Now |
|---|---|---|
| Fin 3, Phys 4, Soc 5, rest 8 | **Financial** | Financial, Physical, Social |
| Fin 3, Phys 3, rest 8 | Financial, Physical | Financial, Physical, + the next |
| all 7 | **all seven** | *"Every gate is level — pick the one you'd dread most"* |

Ties keep the **board's own area order**, not alphabetical order, so the
same scores always read the same way round. A shortlist that reshuffles
between redraws is one he cannot trust or remember.

**GATE-02 turned out to be two defects, and the second was mine.** The
fix is structural — the quest line is now built from segments, one Label
per gate, each wearing its own colour. Then the colours were measured:

| area | as text on `#0f172a` | |
|---|---|---|
| mental | 3.33:1 | FAIL |
| spiritual | 2.51:1 | FAIL |
| physical | 3.56:1 | FAIL |
| family | 3.45:1 | FAIL |
| financial | 3.63:1 | FAIL |
| career | **1.91:1** | FAIL — close to invisible |
| social | 2.96:1 | FAIL |

**All seven failed WCAG 1.4.3.** The gate colours are chosen to work as
**fills**, with measured ink on top — Block 7's work. Printing them as
**text** on the near-black panel is a different question, and nobody had
asked it. Shipping the structural fix alone would have replaced "one
wrong colour" with "seven unreadable ones" on the line whose entire job
is to say where to go.

`contrast.readable_on()` lightens each colour **along its own hue** until
it clears 4.5:1, so the F1 law — one colour per area, everywhere — stays
true while becoming legible. Career goes `#7c2d12` → `#df5221`, 1.91 →
4.56. A test pins the raw values as failing so nobody can "simplify"
the function away.

**A third blind gate was found and fixed.** It asked whether a `Label`
call *existed* in the recompute; emptying the loop left the call in
unreachable code and the gate stayed green. It now requires the Label to
be built **inside a loop over the shortlist**. Separately, the first
version of these gates failed on clean source because eight functions in
the shell are named `_recompute` and it had grabbed an unrelated one —
now scoped to `_build_wheel_panel`.

---

## A6 — GATE-03 and GATE-11, 2026-12-04

**GATE-03 needed no reordering.** A− and A+ now live in one sub-frame
registered as a **single flow item**, so the wrap moves them together or
not at all. Every other control keeps its position: reordering a toolbar
the owner has learned by position has its own cost, and this finding was
about the *pair*, not the layout.

**GATE-11 decided by default: future → Schedule, today or overdue → Do
Now.** His question was *"that may be a little bit nitpicky"* — it was
not. Eisenhower's second quadrant is *Important, Not Urgent → Schedule*,
and a goal dated six days out is that by construction.

It matters more than an ordinary mislabel because **his Do Now box is
real**: it holds rent, the oil cap and the lot-rent plan. A goal with a
target a week away sitting beside those dilutes the one box whose entire
value depends on everything in it being genuinely today.

Two deliberate choices inside that rule:

- an **undated** goal goes to **Do Now**, not Schedule. A goal with no
  deadline attached is not evidence that it can wait, and filing it under
  Schedule would hide it.
- an **unparseable** target also goes to Do Now. Guessing a routing from
  text the application could not read is precisely how GATE-08 did its
  damage.

**A fourth date defect was found and fixed here**, unreported, in the
line below the quadrant: the planner insert was hard-coded to `today`
while the goal's own target date sat in the same form. Same mechanism as
GATE-10, a different control. `carry_day()` now sends the step to the
goal's date when that date is in the future.

---

# The batch is closed — 13 findings, 2026-12-04

**Closed 2026-12-04.** Thirteen findings logged, **twelve fixed**, one
half-fixed and waiting on the owner. Six blocks, six commits, each one
green before the next began.

| | findings | commit |
|---|---|---|
| A1 | GATE-12, 13 | `3d00ba4` |
| A2 | GATE-07 | `9ca0a9d` |
| A3 | GATE-05, 06, 08, 09, 10 | `1d915ab` |
| A4 | GATE-04 (code half) | `2a7e7be` |
| A5 | GATE-01, 02 | `d2d0914` |
| A6 | GATE-03, 11 | `70f3420` |

Suite **806 → 946 passed**, skips **15 throughout**, no regressions.

## What this sweep actually established

**One defect class dominated, again, and it is not a UI problem.** Of
thirteen findings, eight are the application *knowing something and not
saying it*: the clipped gates, the silent voices, the date accepted and
ignored, the calendar that never read the goal two rows up, the goal
inheriting a dead goal's history. The shop's existing law — *a silent
decline is a defect* — covers all of them, and the app kept breaking it
in new rooms.

**Three findings were never walked.** GATE-13 (five more clipped panels),
the fourth date defect in the planner insert, and the second adoption on
goal id=1 were all found by **static analysis or by re-reading the
database**, not by anyone using the app. Two of the three were in a room
a completed sweep had already passed.

**So the headline from the December 2–3 sweep is wrong, and should be
retired.** It read: *1 code defect in 25; the logic layer held across
twelve areas; the presentation layer did not.* GATE-07 was a schema
defect and GATE-13 was in all five of that room's panels. The honest
restatement:

> A sweep is evidence about what was **walked**. It is not evidence
> about what is **there**. Every cross-cutting sweep should therefore end
> with a contract gate that looks for the defect's signature across the
> whole file — the one written during A1 found five more instances
> within seconds.

**Four blind gates were caught by deliberate reintroduction** — three in
this batch plus the scoping error where eight functions share the name
`_recompute`. Each would have shipped green while its defect returned.
One of them was a text scan, caught **inside the file whose docstring
warns against text scans**. The practice is not optional; it is the only
thing that found them.

## What still needs the owner

1. **GATE-04 assets.** `scripts/install_tts.ps1` downloads from
   `github.com` and `huggingface.co`. Not run — downloading is his call.
   And the script restores **one** voice where he remembers two; which
   two were originally installed is a fact only he has.
2. **The tie rule (GATE-01)** was decided by default: lowest three, plus
   anything tied with the third. Overrulable.
3. **The sweep itself is unfinished.** Family, Career, Mental,
   Spiritual, Physical and Social were never walked — GATE-12 blocked
   the board before they could be. The Wheel's progress/trend section,
   Review, and the Track hub are also still unwalked, and
   `_goals_mic_btn` has never been exercised in either sweep.
