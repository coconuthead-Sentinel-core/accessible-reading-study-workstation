# Toolbar groups — 2026-12-16

The owner agreed to this layout on 2026-12-16, after Falcon 4 measured
the live Tk widths and the imaging assistant drew the schematic.
Code is not in this record. The picture is
[toolbar-groups-2026-12-16.jpg](toolbar-groups-2026-12-16.jpg).

## Four lines

1. **Intent.** A person can read what each toolbar picker sets, and the controls for one job stay together.
2. **Sentinel fact.** The bar serves the text of this sitting. The label on the control is the shared reference.
3. **Not built.** No new voice, no new dictation, no second bar, no gear, no move of Tour or Undock, and no change to what the buttons do. Scope, Highlight, Voice, and Speed do not go in one frame. The dropdown mark does not replace the picker’s value.
4. **Behavior.** Five groups, each one item in the wrapping strip. The name sits above its picker. Dictate is Quality and Voice note. Read is Read, Scope, and Highlight. Voice is Voice and Speed. Text is the A− / A+ pair and Format. Actions stay Add, Save, and Delete. On a 1097-wide window the first row is Dictate, Read, and Voice, and the second row is Text and Actions. On a 760-wide window a whole group wraps, and no group is wider than the strip. Tour and Undock stay on the right.

## Pseudocode

```
grip stays on the left
Tour and Undock stay on the right
the middle strip wraps by whole group

labeled picker:
    a frame
    the short name above
    the OptionMenu below, dark style kept
    the menu still shows its value
    the dropdown mark is separate from that value

Dictate = Voice note + Quality
Read    = Read + Scope + Highlight
Voice   = Voice + Speed
Text    = A− and A+ together + Format
Actions = Add, Save, Delete

each group is one item in the strip
each group stays under the width of the strip at 760
at 1097 the five groups land on two rows
before a merge, measure both widths in Tk:
    every group's right edge is inside the strip
    Tour and Undock stay inside the window
```

## What the picture shows

The 1097 sketch has two rows. Row 1 is Dictate, Read, and Voice.
Row 2 is Text and Actions. The grip is on the left. Tour and Undock
are on the right.

The 760 sketch wraps whole groups. Row 1 is Dictate and Read.
Row 2 is Voice. Row 3 is Text and Actions. Tour and Undock stay
at the top right. No group is split.

The group names sit under the boxes. The picker names sit above
the values. That is the diagram the owner accepted.

## Sprint

Falcon 4 sent the green light on 2026-12-16. Falcon 1 authorized
the sprint in the same sitting. The five groups are built in
`_build_floating_toolbar_widgets`. Each group is one item in the
wrapping strip. The name sits above the picker. The menu indicator
stays separate from the value.

Falcon 1 opened the live bar. Falcon 4 compared it to the diagram
on 2026-12-17 and named four gaps: no box or name under a group,
the hollow menu mark, buttons sitting high beside the pickers, and
Tour beside Undock. The visual pass draws a 1px box around each
group and puts Dictate, Read, Voice, Text, and Actions under the
controls. The hollow mark is off. A separate ▾ posts the menu and
is not stored in the value. Voice note, Read, and the A− / A+ pair
pack in the center of their rows. Tour sits above Undock in one
right-edge frame, created before the wrapping strip.

`tests/test_toolbar_groups.py` measures a mapped window with the
long Microsoft David voice. At 1097 the rows are still Dictate,
Read, and Voice, then Text and Actions. Stacking Tour makes the
strip wider, so at 760 Voice and Text share the middle row and
Actions wraps alone. Each group stays whole, and the right edge
stays inside the bar.
