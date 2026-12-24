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

## Implementation & verification — 2026-12-17 (Antigravity)

Owner authorized Antigravity to take over coding and fix the toolbar to
match the accepted schematic on branch `antigravity/toolbar-groups-redesign`
(from `origin/main` `f099c4e`).

- **Pure layout kernel (`lyceum/toolbar_layout.py`):** zero-Tk module
  owning the five canonical groups in two visual tiers (`Tier 0`:
  Dictate, Read, Voice; `Tier 1`: Text, Actions), whole-group flow
  placement (`place_tiered_flow`) with per-row height equalization,
  compact floating natural sizing (`natural_tiered_size`), and
  bottom-centered border-notch geometry (`group_border_geometry`).
  Covered by 10 headless unit tests in `tests/test_toolbar_layout.py`
  (including WCAG 2.1 SC 1.4.3 ≥ 4.5:1 checks on every toolbar surface).
- **Tkinter shell (`sentinel_personal_development.py`):**
  - Left rail: 2×4 dot drag grip + 1 px vertical divider.
  - Right rail (created and packed before `_FlowFrame`, honoring F5):
    1 px vertical divider + stacked rounded pills (`❓ Tour` over
    `⇱ Undock` / `⇲ Dock ▼`).
  - Five rounded-corner `_GroupCard` containers with bottom-centered
    titles embedded directly in the bottom border line (`Dictate`,
    `Read`, `Voice`, `Text`, `Actions`) and equalized row heights.
  - Six unified rounded dropdown pills (`Quality`, `Scope`, `Highlight`,
    `Voice`, `Speed`, `Format`) with caption above, native Motif
    indicator off, pure `StringVar` value kept separate from the
    anti-aliased chevron button inside the same rounded border.
  - Real native `tk.Button` subclasses (`_PillButton` and `_BeaconButton`)
    rendering anti-aliased rounded pills, a crisp play triangle on
    `Read`, sleek rounded `A−` / `A+` pills with an active highlight
    ring, and glowing green / yellow / red beacon lamps under `Add`,
    `Save`, and `Delete` (with pure-Tk fallbacks when Pillow is absent).
- **Measured real-Tk verification (`tests/test_toolbar_groups.py`):**
  - 1097 px wide (`strip=955 px`, `host_h=161 px`): two rows
    `[["Dictate", "Read", "Voice"], ["Text", "Actions"]]`, aligned row
    heights (68 px / 71 px), zero clipping.
  - 760 px wide (`strip=618 px`, `host_h=235 px`): three rows
    `[["Dictate", "Read"], ["Voice"], ["Text", "Actions"]]`, whole-group
    wrap, zero clipping.
  - All 9 toolbar buttons verified as real `tk.Button` instances firing
    their callbacks, plus recording/reading/Tour-flash state restoration.
  - Full-path QA walk caught and fixed an undocking bug where
    `_ftb_size_to_contents` measured the floating `Toplevel` before
    `_FlowFrame.finalize()` ran (collapsing the undocked bar to `420×78`
    and opening off the right edge of a 1097 px display). Now opens
    centered inside the screen at full 2-row size (`933×157`), grows when
    narrowed, and is pinned by `test_undocked_size_to_contents_fits_all_five_groups_on_two_rows`.
- **Full CI gate (`scripts/ci_test_gate.py`, Python 3.13):**
  `ran 1357 | failures 0 | errors 0 | skipped 0` (exit 0).
- **Pending:** owner live-screen acceptance on the Windows install after
  branch review and merge.

## Integration decision — 2026-12-23

The owner chose to retain the newer seven-group implementation already on
`main`. The five-group branch variant, including its stacked Tour/Undock
rail and five-group layout assertions, is historical and does not replace
the current behavior. Its commits remain in the merge history; the current
toolbar source and seven-group tests are retained. The current layout is
described in [`Rebuild-Blueprint.md` §10](../wiki/Rebuild-Blueprint.md#10-the-floating-toolbar-control-cluster-the-safe-spot).
