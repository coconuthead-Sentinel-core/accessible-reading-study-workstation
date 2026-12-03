# Pseudocode on file — the 2026-12-03 QA fixes (Blocks 7 and 8)

**Shop:** Sentinel's Forge · **Item:** Sentinel Personal Development
**Commits covered:** `16f497f` (Block 7 · QA-20), `737e54a` (Block 8 ·
QA-03, 08, 10, 11, 12, 15, 16, 25 + part of QA-07)

> **Honest note on where this sits in the lifecycle.** `classroom-code`
> requires pseudocode **before** code. These nine fixes were written
> against a finding board rather than against a blueprint, so this
> document is **documentation, not design** — it records what the
> algorithms are so they can be reviewed, referred back to and taught
> from. It does not pretend to be the artifact that preceded them.
> Calling it a blueprint after the fact would be the kind of paperwork
> mismatch this shop grades as an F.

Scope of this file: the **algorithms** the fixes introduced. Mechanical
substitutions (263 call sites switching from a literal to a function
call, three scrollbars deleted) are not algorithms and are not restated
here; they are recorded in `docs/QA_SWEEP_2026-12.md` under WORK LOG.

---

## Block 7 — QA-20, the palette

### 1. The central one: choosing a label colour

```text
ALGORITHM Ink-For
INPUT:  background  — a colour the control is filled with
        light      — the pale ink available  (default white)
        dark       — the deep ink available  (default the page colour)
        fallback   — ink to use when background cannot be measured
OUTPUT: whichever ink a reader can actually see on that fill
INVARIANT: the ink returned is never the WORSE of the two available
POSTCONDITION: this function never raises; it runs at 263 call sites

1   TRY
1.1     ratio_light ← CALL Contrast-Ratio(background, light)
1.2     ratio_dark  ← CALL Contrast-Ratio(background, dark)
2   ON FAILURE                       // Tk accepts names like "red"
2.1     IF fallback is given
2.1.1       RETURN fallback
2.2     ELSE
2.2.1       RETURN light             // the ink that shipped before QA-20
3   IF ratio_light >= ratio_dark
3.1     RETURN light
4   ELSE
4.1     RETURN dark

ASSERT the returned ink's ratio = MAX(ratio_light, ratio_dark)
ASSERT failure degrades to the OLD behaviour, never to something worse
```

### 2. The arithmetic it rests on

```text
ALGORITHM Contrast-Ratio
INPUT:  colour_a, colour_b — two sRGB colours
OUTPUT: their WCAG 2.1 contrast ratio, from 1.0 to 21.0
INVARIANT: order-free — Ratio(a,b) = Ratio(b,a)

1   lum_a ← CALL Relative-Luminance(colour_a)
2   lum_b ← CALL Relative-Luminance(colour_b)
3   hi ← MAX(lum_a, lum_b)
4   lo ← MIN(lum_a, lum_b)
5   RETURN (hi + 0.05) / (lo + 0.05)


ALGORITHM Relative-Luminance
INPUT:  colour — '#rrggbb'
OUTPUT: 0.0 for black, 1.0 for white
NOTE:   the sRGB transfer function is PIECEWISE. A single-branch version
        passes black and white and is wrong in between.

1   (r, g, b) ← the three channels of colour, each scaled to 0.0 … 1.0
2   FOR EACH channel c in (r, g, b)
2.1     IF c <= 0.03928
2.1.1       c ← c / 12.92                       // the linear branch
2.2     ELSE
2.2.1       c ← ((c + 0.055) / 1.055) ^ 2.4
3   RETURN 0.2126 x r + 0.7152 x g + 0.0722 x b  // green carries most

ASSERT Relative-Luminance('#000000') = 0.0
ASSERT Relative-Luminance('#ffffff') = 1.0
```

### 3. Which floor applies — the step that stops a false pass

```text
ALGORITHM Required-Ratio
INPUT:  point_size, bold
OUTPUT: the WCAG 1.4.3 AA ratio that applies AT THAT SIZE
WHY:    3:1 is for LARGE text only. Reading 3:1 off the spec and
        applying it everywhere would have declared this palette
        compliant without changing one thing.

1   IF bold
1.1     threshold ← 14 points
2   ELSE
2.1     threshold ← 18 points
3   IF point_size >= threshold
3.1     RETURN 3.0                   // large text
4   ELSE
4.1     RETURN 4.5                   // everything this shell draws

ASSERT Required-Ratio(11, bold) = 4.5     // the buttons
ASSERT Required-Ratio(9,  bold) = 4.5     // the tab strip
```

### 4. Auditing a whole palette — and the one place silence is forbidden

```text
ALGORITHM Audit-Palette
INPUT:  palette   — a table of name → colour
        behind    — what the controls sit on
        point_size, bold — the size they are actually drawn at
OUTPUT: for each colour: its chosen ink, both ratios, both verdicts
WHY:    Ink-For degrades quietly so one odd colour cannot take a window
        down. An AUDIT must do the OPPOSITE. If it quietly skipped what
        it could not measure, the gate would read silence as compliance.

1   results ← empty
2   FOR EACH (name, colour) in palette
2.1     ink ← CALL Ink-For(colour)
2.2     TRY
2.2.1       text_ratio     ← CALL Contrast-Ratio(colour, ink)
2.2.2       non_text_ratio ← CALL Contrast-Ratio(colour, behind)
2.3     ON FAILURE
2.3.1       record name as measurable ← FALSE, both verdicts ← FAIL
2.3.2       CONTINUE to the next colour     // reported, not skipped
2.4     record name with:
2.4.1       measurable      ← TRUE
2.4.2       passes_text     ← text_ratio >= Required-Ratio(point_size, bold)
2.4.3       passes_non_text ← non_text_ratio >= 3.0
3   RETURN results

ASSERT an unmeasurable colour appears in the results as a FAILURE
ASSERT no colour is absent from the results
```

### 5. The one control whose fill is chosen at run time

```text
ALGORITHM Repaint-Area-Badge
INPUT:  the badge widget, the life area currently selected
OUTPUT: nothing — the badge is repainted
WHY:    the badge's fill is one of SEVEN area colours, applied after the
        widget is built. An ink fixed in the constructor would be
        measured against whichever area happened to be selected first
        and wrong for the other six.

1   fill ← the colour of the selected area, or the neutral slate
2   CALL configure(badge) WITH
2.1     background        ← fill
2.2     active background ← fill
2.3     foreground        ← CALL Ink-For(fill)      // moves WITH the fill
2.4     active foreground ← CALL Ink-For(fill)

ASSERT the ink is set in the SAME step as the fill, never earlier
```

---

## Block 8 — the Do Later batch, as one convention

> **The convention all eight findings reduce to:** a label is shown at a
> width it can be READ at, a cut is shown as a cut, and a control is
> drawn only if it can act.

### 6. Fitting a label to the room that exists

```text
ALGORITHM Fit
INPUT:  text, width — characters available, ellipsis — the cut mark
OUTPUT: text at most `width` characters long, with any cut MARKED
INVARIANT: LENGTH(result) <= width, for every width and every text
WHY:    a preview that merely STOPS is indistinguishable from an entry
        that is genuinely that short. That is how QA-16 read on screen.

1   IF width is missing OR width <= 0
1.1     RETURN empty
2   IF LENGTH(text) <= width
2.1     RETURN text                        // it fits; touch nothing
3   keep ← width - LENGTH(ellipsis)         // the mark counts INSIDE
4   IF keep <= 0
4.1     RETURN the first `width` characters // a letter says more than a mark
5   RETURN (first `keep` characters, trailing space trimmed) + ellipsis

ASSERT LENGTH(result) <= width              // tested at widths 1 … 39
```

### 7. Sizing a control for every label it can ever show

```text
ALGORITHM Widest
INPUT:  labels — every state a control can be told to display
OUTPUT: the length of the longest one
WHY:    QA-03. The mic button was CREATED saying "Voice" and
        reconfigured to "Voice note" — one state under two spellings,
        five characters apart. Inside a PanedWindow the pane keeps the
        width it was given, so it rendered "Voice not".

1   RETURN MAX(LENGTH(label)) over all labels that are present
2   IF there are none, RETURN 0

ASSERT the control is sized from THIS, not from the label it is born with
ASSERT a state added later is therefore accommodated with no edit here
```

### 8. A separator is drawn only when both its sides exist

```text
ALGORITHM Clean-Title
INPUT:  title — what is in the title box at SAVE time
OUTPUT: the title with no dangling separator
WHY:    QA-11. The auto-stamp HAS to end in " — ", because it is
        prefilled into an entry box and the owner types after it. So the
        repair cannot live at prefill; it belongs at save. If he typed
        nothing, the separator had nothing to separate.

1   title ← collapse every run of whitespace in title to one space,
            and trim both ends
2   WHILE title is not empty AND its LAST character is a separator
2.1     remove that last character
2.2     trim trailing whitespace
3   RETURN title

// Separators: em dash, en dash, hyphen, middle dot, colon, comma,
// semicolon, slash, pipe.

ASSERT a LEADING separator is left alone — a title he chose to begin
       with a dash is his business
ASSERT "Mon Nov 16, 2026 · 21:23 — "            → "Mon Nov 16, 2026 · 21:23"
ASSERT "Mon Nov 16, 2026 · 21:23 — Chapter 4"   → unchanged
ASSERT " — "                                     → empty, so the caller's
       "derive a title from the body" branch fires
ASSERT "2026-12-01" → unchanged  // contains hyphens, ends in a digit
```

### 9. Asking the widget instead of guessing

```text
ALGORITHM Journal-Preview-Width
INPUT:  the Journal list widget
OUTPUT: how many characters of body text it can actually show
WHY:    QA-16. The old code hard-coded 36 against a pane that drew about
        twenty, so the app computed a preview it could not display.

1   IF there is no list widget
1.1     RETURN the fallback                      // 18 characters
2   pixels ← the widget's width on screen
3   IF pixels <= 1
3.1     RETURN the fallback     // not mapped yet; the next refresh fixes it
4   char_width ← the width of one character in the widget's OWN font
4.1     // the list is monospace, so this is the real answer, not an average
5   budget ← FLOOR(pixels / char_width) - 15
5.1     // " YYYY-MM-DD  " is 13 characters of date column,
5.2     // and the vertical scrollbar eats roughly two more
6   RETURN MAX(fallback, budget)

ASSERT the number comes from the WIDGET, never from another constant
ASSERT the first draw, before the window is mapped, still shows something
```

### 10. A window sized by its contents

```text
ALGORITHM Size-Toolbar-To-Contents
INPUT:  the undocked toolbar window, its remembered position
OUTPUT: nothing — the window is sized and placed
WHY:    QA-25. It was fixed at 830 x 36 while the bar draws as TWO rows,
        so undocking silently dropped Read, both pickers, A-/A+ and the
        whole traffic light — the controls the toolbar exists FOR. And
        minsize(160, 30) let it be shrunk smaller still. A guessed
        number cannot survive a control being added, and several have
        been added since 830 x 36 was written.
ORDER:  the widgets are built FIRST. Measuring an empty frame would give
        the same wrong answer with more ceremony.

1   TRY
1.1     force the geometry manager to run        // else the ask returns 1
1.2     need_w ← MAX(the window's required width,  floor width)
1.3     need_h ← MAX(the window's required height, floor height)
1.4     need_w ← MIN(need_w, screen width  - 80)   // never off-screen
1.5     need_h ← MIN(need_h, screen height - 120)
1.6     IF a position was remembered
1.6.1       (x, y) ← that position
1.7     ELSE
1.7.1       (x, y) ← the default corner
1.8     place the window at need_w x need_h + x + y
1.9     set its MINIMUM to need_w x need_h
1.9.1       // so he may move it but not shrink it back to broken
2   ON FAILURE
2.1     place it at a generous default and set the floor
2.1.1       // opening too large is recoverable; opening 36px tall is the defect

ASSERT the sizing step runs AFTER the widgets are built
ASSERT the floor is tall enough for two rows of controls
ASSERT the remembered position survives the resize
```

### 11. Putting a capability where he was already looking

```text
ALGORITHM Build-Reader-Context-Menu   (the ordering decision only)
INPUT:  the reading area
OUTPUT: its right-click menu
WHY:    QA-08 and QA-10. "Add to topic…" was item 31 of 33, three lines
        BELOW the Copy he opens this menu to reach. He filed a paragraph
        the seven-step way, then said — after being told the item existed
        — "There's no way to directly paste it into topics that I can
        see." Two reports from the only user, the second one post-hoc.
SETTLED FIRST: the item is added UNCONDITIONALLY. Nothing hides it. So
        the cause is DENSITY, and the repair is position, not another
        control.

1   add, in this order, the SEND-THE-SELECTION-SOMEWHERE group:
1.1     "Add to topic…"
1.2     "Add to Study Notes"
1.3     "Look up in glossary"
2   add a separator
3   add the clipboard verbs: Cut, Copy, Paste
3.1     // they lose nothing by being second: he already knows where
3.2     // they are, which is how he found them in the first place
4   add the remaining study actions as before

ASSERT "Add to topic…" is constructed BEFORE "Copy"
ASSERT each hoisted item appears in the first four positions
ASSERT no hoisted item is listed TWICE — hoisting without removing the
       original would be a new defect wearing the fix's clothes
ASSERT none of them has become conditional — that would be a hiding
       condition, a different and larger defect, and position would not
       help it
STOP → owner decides whether the hoisted position is where he looks.
       That the item is now in the first four is asserted by a gate;
       whether it is FINDABLE can only be answered by him opening the
       menu.
```

---

## What a gate must do, as an algorithm

Recorded because it is the method that caught a blind gate of mine
today, and because it is the rule three earlier failures on this board
did not make automatic.

```text
ALGORITHM Write-A-Regression-Gate
INPUT:  a defect that has just been fixed
OUTPUT: a test that fails if the defect returns
1   ASK: is this a question about TEXT, or about CODE?
1.1     "does this literal appear anywhere"        → a text scan is allowed
1.2     "does this code CALL x" / "in what ORDER"  → PARSE the file
1.2.1       // every fix here is commented with the pattern it replaced,
1.2.2       // so a text scan matches its own documentation. This has
1.2.3       // now happened FOUR times on this board.
2   name the exact call site, not the function it lives in
2.1     // a gate satisfied by the WRONG call site is blind
3   reintroduce the defect ON PURPOSE and run the gate
3.1     IF the gate still passes
3.1.1       the gate is decoration — rewrite it and go to 3
4   restore the source and byte-compare it against the original
5   RETURN the gate

ASSERT checking that a gate is GREEN is not checking that it WORKS
```

---

**Filed:** 2026-12-03, at shop shutdown. A copy is in
`OneDrive\Desktop\Claude AI\Portfolio\boards\` so it can be read,
copied and listened to outside this repository.
