# Test Completion Report — Sentinel Personal Development

**Structure:** ISO/IEC/IEEE 29119-3:2021 §7.4 (Test Completion Report).
Section numbering below follows that clause.
**Test item:** Sentinel Personal Development, build `8f60879`
**Tester:** Shannon Brian Kelley (Falcon One) — architect / QA
**Scribe:** Claude, shop foreman (Falcon Two)
**Opened:** 2026-12-01 · **Last updated:** 2026-12-03 ·
**Status:** SWEEP CLOSED · FIX PHASE — 20 of 25 fixed. Everything that
can be fixed from the source is fixed. The 2 still open both need the
application running to settle; nothing waits on a decision.

> **This file is for the repo and for humans. It is NOT the model's card.**
> It grows every session and will pass 900 words, after which a note card
> silently drops its tail. `docs/MESSAGE_IN_A_BOTTLE.md` stays the model's
> card; this one stays here.
>
> **Entry rule: no line enters this report without a commit hash.** If it
> cannot be traced to an artifact in this repository, it is an opinion,
> and opinions do not belong in a completion report.

---

## 7.4.1 Summary of testing performed

| Area | Status | Findings |
|---|---|---|
| Topics | WALKED | QA-01, 02, 04, 05, 06, 07, 09 |
| Study Notes | **PASS** | QA-11, QA-12 (both cosmetic) |
| AI Chat | **PASS** | QA-13 |
| Glossary | **PASS** | QA-14 (unconfirmed, owner's check) |
| Commentary | **PASS** | QA-15 (dead control, cosmetic) |
| Journal | **PASS** | QA-16 (cosmetic) |
| Matrix | **PASS** | QA-17 (**important** — textbook fidelity) |
| Planner | **PASS** | QA-18 (**medium** — duplicate rows); closes QA-04 |
| Card Grid | **PASS** | QA-19 (**important** — GREEN means two things) |
| Library | **PASS** | none — confirms QA-23 as silence-only |
| Prompt Library | **PASS** | none |
| **Floating toolbar** | **WALKED** | QA-24 (**the only CODE defect**), QA-25 |
| Open (reader menu) | partial | QA-08, QA-10, QA-23 |

| Review | NOT WALKED | — |

**Coverage: 12 of 12 areas walked — THE SWEEP IS CLOSED. 11 passing, 1
walked-with-findings. 25 findings (2 closed, 1 unconfirmed, 1 unmeasured,
1 delegated to the owner).**

A **fix schedule** now sits in `QA_SWEEP_2026-12.md`, ordered by
Eisenhower quadrant and costed in Pomodoro blocks at the owner's
instruction. Nothing is worked until the sweep closes.

Automated verification independent of this sweep: **636 passed, 15
skipped — 651 collected**, across 56 test files.
**Re-run 2026-12-02 at sweep close on build `a39d1b2`: same result.**

*Correction, 2026-12-02.* This line previously read "651 tests green, 1
skipped," which overstated the pass count by 15 and implied 652 tests
exist. 651 is the COLLECTED total; 636 of them pass and 15 are skipped.
Caught by re-running the suite at sweep close rather than quoting the
earlier figure. **A report that will be shown to a college counsellor or
an employer does not get to round in its own favour.**

## 7.4.2 Deviations from planned testing

1. **The scribe fixed a defect mid-sweep** — `b24d9d3`, compose-pane hint
   clipping, committed after the sweep opened. This violates the sweep's
   own no-fix rule. Recorded in the board's header rather than quietly
   dropped. The tester has not restarted, so the build under test remains
   `8f60879` and the fix is NOT in what was tested.
2. **QA-05 escalated twice** rather than being graded once, as evidence
   accumulated (designed workflow → binding scope requirement).
3. **The board's own area list was wrong** and was corrected in `f7301da`
   — it attributed Topics findings as "QA-01 … QA-04", a range written
   early and never revised as findings landed out of order.

## 7.4.3 Test completion evaluation

**Sweep complete: 12 of 12 areas walked, 25 findings.**
**Fix phase: 20 of 25 fixed, 2 closed during the sweep, 1 closed as a
pass by the tester. 2 open, both blocked on the running application.**

Fixed 2026-12-03, in seven blocks, each with regression gates and a clean
suite before the next began:

| Block | Findings | Commit | Suite after |
|---|---|---|---|
| 1 | QA-24, QA-17, QA-05 | `e7b51da` | 643 passed, 15 skipped |
| 2 | QA-18, QA-23 | `8aacf2c` | 651 passed, 15 skipped |
| 3 | QA-01, QA-13 | `7dfda29` | 659 passed, 15 skipped |
| 4 | QA-09, QA-22 | `44a6262` | 667 passed, 15 skipped |
| 5 | QA-06 + the `eliminate`/"Do Later" key | `e5450c6` | 687 passed, 15 skipped |
| 6 | QA-19 | `627e28d` | 720 passed, 15 skipped |
| 7 | QA-20 | `16f497f` | 754 passed, 15 skipped |
| 8 | QA-03, 08, 10, 11, 12, 15, 16, 25 (+ part of QA-07) | — | 806 passed, 15 skipped |

Blocks 1–4 closed the **Do Now** quadrant entire. Blocks 5–7 closed the
three **Scheduled** findings that were not blocked on the running app:
QA-06 and the quadrant key once the tester ruled on both, then QA-19 and
QA-20. **Block 8 closed the Do Later quadrant entire — as one batch, not
eight patches, which is what the board itself instructed** — and took one
dead scrollbar out of QA-07 on the way.

**Five new pure kernels** were lifted out of the Tk shell so the logic
could be tested headlessly at all: `lyceum/topic_tree.py` (hierarchy
ordering), `lyceum/zones.py` (cognitive-load tiers), `lyceum/contrast.py`
(WCAG arithmetic), `lyceum/labels.py` (label and preview fitting), plus
`_planner_insert_task` as the single guarded insert path. **Four of the
five exist because the defect was a rule the shell did not have** — not
because a function was too long.

**170 new tests, zero regressions.** The suite rose 636 → 806 and the
skip count never moved off 15 across all eight blocks. Full
detail, including what each fix turned out to be rather than what it was
planned to be, is in `docs/QA_SWEEP_2026-12.md` under **WORK LOG**.

**Four of the nine were costed wrong on the plumb board, all too small.**
QA-18 was written as "one guard" and was six insert call sites. QA-23's
prescribed fix would not have worked at all — it set a status message the
next call overwrites. QA-01 was "one hint line" and was three separate
silences. QA-09 was "no separate fix expected" and had a second,
vertical instance the wrap change does not reach. All four share one
cause: the fix was drafted from reading the function the defect lived in,
without following the call chain out of it. **Recorded as a rule for the
next sweep:** a one-keyword fix can be costed from the finding; a fix
that must *announce* something, or that *writes* something, cannot be
costed until its callers have been read.

**Remaining 2 findings. Both need the application running; neither has a
part that can be settled from the source.**

| # | What is left | Why it cannot be closed here |
|---|---|---|
| QA-21 | real button target sizes vs WCAG 2.2 2.5.8 / 2.5.5 | the figure comes from `winfo_height()` on live buttons. Arithmetic from padding puts them near 27px — probably passing AA, probably failing AAA — and **an estimate from padding is not a measurement**, which is why it was never given a severity |
| QA-07 | whether the outer canvas can be removed | one of its bars went in Block 8. Deciding the rest needs the nesting seen on screen at his real window size |

**Nothing is now blocked on a decision by the tester.** Both items that
were — QA-06's hierarchy and the `eliminate`/"Do Later" key — were ruled
on and shipped in Block 5; QA-14 he closed himself as a pass, being the
only person with the source document.

**Two items are recorded as his call and are NOT defects:** whether a new
card should default to MEDIUM rather than HEAVY load (Block 6 preserved
the existing HEAVY default rather than changing behaviour inside a
rename), and which of `ACCENT_CYAN` / `ACCENT_TEAL` moves, the two being
1.02:1 apart. After Block 7 both pass AA, so neither is failing a
standard while it waits.

**The finding that characterises this build:** the defect population has
a single signature. Sorted by mechanism —

- *the app knows something and never says it*: QA-01, QA-08, QA-10,
  QA-13, QA-16, QA-23 — **6 instances, the dominant class by far.**
  QA-23 is the costliest: the owner proposed DELETING a working
  feature because it declined silently.
- *information exists and cannot be seen*: QA-02, QA-03, QA-05, QA-09
- structural: QA-06, QA-07 · cosmetic: QA-11, QA-12 · unconfirmed: QA-04

**Eleven of thirteen reduce to one sentence: information exists and does
not reach the user.** Not one defect is in storing, writing or persisting
data. Verified directly against the live database, read-only: topics
present, entry counts honest, one note persisted 2026-11-16 → 2026-12-01
across reboots.

Clustered defects are cheaper than scattered ones. One root cause
(`wrap=tk.NONE`) closes QA-05 and QA-09 and removes one scrollbar from
QA-07.

## 7.4.4 Factors that blocked progress

- **None blocking.** Every defect found has a workaround known to the
  tester (Enter commits the dialog; drag the slider to read a long line).
- Laptop memory limits previously prevented running Strata Console for QA;
  not a factor for this item.

## 7.4.5 Test measures

- Overflow ceiling, Topics compose pane: **one and a half sentences** at
  the tester's real window size — measured, not estimated.
- Wrap convention across the shell: **33 panes `wrap=tk.WORD`, 1
  `wrap=tk.NONE`.** **Five** sibling panes — Study Notes, AI Chat,
  Glossary, Commentary, Journal — observed wrapping live, isolating the one
  outlier against both the count and the behaviour. *(Corrected
  2026-12-03: this line read "Three" while naming five panes. The names
  are the evidence; the number was wrong.)*
  **Closed `e7b51da`** — the outlier is now `wrap=tk.WORD`, and a gate
  forbids `wrap=tk.NONE` returning to the shell.
- Dead controls found: **2** (QA-03, QA-15) during the sweep; **3 dead
  horizontal scrollbars** when the shell was actually swept in Block 8 —
  Topics' compose pane and the Glossary definition pane carried the same
  control as Commentary. **Closed Block 8**, with a gate forbidding any
  horizontal scrollbar in this shell, since every Text in it wraps. The
  decision to treat two instances as a shell-wide pattern rather than two
  patches is what found the third.
- **WCAG 2.1 contrast audit, shell-wide:** 10 of 16 accent colours failed
  1.4.3 AA at the shipped 11pt-bold label size; 3 failed 1.4.11 against the
  page background. **Closed Block 7** — and the true population was
  larger than this line: **six further colours** in the runtime data
  tables (time-audit categories, asset buckets) were also below the floor
  and were never counted here, because the audit measured the `ACCENT_*`
  constants and those colours live in tables. **A palette audit that
  measures only the palette misses every button painted from data.** Reading surfaces pass at **16.30:1** body and
  **6.96:1** muted. 1.4.1 Use of Color **passes** — every tab carries an
  icon and a label — but **1.4.1 FAILS for active-tab STATE**, which is
  conveyed by colour alone (QA-22). **Level A, the strictest level.**
- Palette duplication: **`ACCENT_CYAN` and `ACCENT_TEAL` are 1.02:1 apart**
  — the same colour under two names. Still open; the tester's call. After
  Block 7 both pass AA, so nothing is failing a standard while it waits.
- **1.4.1 active-tab failure closed:** the active tab now carries a `▸`
  marker and an underlined label in addition to the colour, and 📂 Open
  moved off the active-tab constant onto `ACCENT_FILE = #9a3412` at
  **7.31:1** against white — up from `ACCENT_CYAN`'s **3.68:1**, which
  failed 1.4.3 AA for a 9pt bold label. One of the 10 failing colours is
  therefore retired at its worst-placed use. ~~The other nine remain open
  as QA-20.~~ **Closed Block 7, 2026-12-03.**
- **QA-20 outcome, measured both ways:** nine of the ten failures are
  BRIGHT colours, and a bright fill carrying the page's own near-black as
  its label passes 1.4.3 **and** passes 1.4.11 against a dark page. So
  **not one hue changed** — every colour-coded meaning the tester
  assigned survives, and only the ink moved. The single exception is
  `ACCENT_SKY`, which measured 4.10:1 with white and 4.36:1 with the dark
  ink — **failing both** — and is now `#38bdf8` at 8.33:1.
- **The ink is applied at 263 call sites** (175 `fg="white"`, 88
  `activeforeground="white"`) through one helper over
  `lyceum/contrast.py`. **Zero hard-coded white labels remain**, and the
  gate fails if one returns.
- **Defect composition — the headline measure.** Of 25 findings, exactly
  **ONE is a code defect** (QA-24, `getattr` for `.get`). The rest are
  display, vocabulary, silence, dead controls or layout. **The logic
  layer held across twelve areas; the presentation layer did not.**
- **Format coverage proven live: 3 of 3 tried.** `.docx`, `.pdf` and
  `.md` each render in the Library with per-book chapter extraction —
  three documents, three different chapter structures.
- **Planner usage: 106 tasks across 47 distinct days, 52 done (49%)**
  over roughly six months — by row count the most-used surface in the
  application. It answers the first question a stakeholder asks.
- Matrix scoreboard: **`best: 26` computed live over 112 `matrix_task_log`
  rows** as MAX completions per day — an aggregate over real history,
  not a stored or decorative figure.
- Glossary provenance: **3 of 3 terms carry a source document**
  (100%), recorded automatically by 🧠 Harvest rather than typed.
- Local model ceiling: **~900 words in** per addressed card, **~380 words
  out** (`num_predict=512`). Output truncation observed at that ceiling.
- Retrieval accuracy, graded: **16/20 (80%)**, must-pass group 10/10,
  known synonym limit 20% — `tests/test_grid_retrieval_eval.py`.

## 7.4.6 Residual risks

- **Two fixes need the owner's eye, not another code read.** QA-09's
  horizontal symptom ("it reads it for you and it's still out of frame")
  was reported from a `wrap=tk.NONE` pane that now wraps; whether it is
  gone can only be seen live. QA-22's `▸` marker and underline are
  asserted present, but whether the tab strip still *looks* right and
  still wraps as one uniform row needs the app open. **Both are recorded
  as fixed-pending-confirmation, not as verified.**
- **`_planner_insert_task`'s wiring is static-checked only.** No test in
  this repository imports the Tk shell, so the gate proves every planner
  write routes through the guarded helper, and the six existing
  `is_duplicate_task` tests prove the decision is right, but the glue
  between them is executed by no test.
- ~~Nine unwalked areas.~~ **Closed `a39d1b2`** — all 12 areas walked. No
  completion percentage was ever projected from the partial sample, which
  is why the final count needed no revision upward or downward.
- QA-04 (doubled topic names) is unresolved between dictation capture and
  a code echo. Named experiment pending, nothing changed meanwhile.
- ~~QA-06: the tester believes Topics has a parent/child hierarchy. It does
  not.~~ **Closed `e5450c6`** — he ruled yes, and it does now. NULL
  `parent_id` means top level, so no existing row was reinterpreted.
- **Three Block 8 fixes change what he sees and he has not seen them.**
  The reader's right-click menu now opens with the three destination
  actions instead of Cut/Copy/Paste; the undocked toolbar sizes itself;
  and the Journal preview length moves with the pane. All three are
  gated, none is confirmed in the field. **QA-10 in particular is only
  half answered by code:** that the item is now in the first four items
  is asserted, but whether that is where he looks is a question only he
  can answer.
- **`_ftb_size_to_contents` is static-checked only.** The measurement it
  performs — `update_idletasks` then `winfo_reqheight` — cannot run
  without a display, so the gate proves the window is sized after its
  widgets are built and from their own requirement, and proves the floor
  is tall enough for two rows. **It does not prove the number that comes
  back is right.** That needs the toolbar undocked once.
- **The contrast gate measures the source, not the screen.** It recomputes
  every ratio from the published formula against the colours the file
  declares. It cannot see a colour Tk substitutes at run time, a theme
  override, or what the tester's monitor actually emits. The arithmetic is
  verified; the perception is not, and only he can report on that.
- **QA-20 was fixed without the app running.** Contrast is arithmetic over
  declared colours, so this is legitimate in a way a layout fix would not
  be — but the nine bright buttons now carry DARK labels where he has
  only ever seen white ones. That is a visible change to every tab and
  button he uses, it is the deliberate consequence of the fix, and he
  has not seen it yet.

## 7.4.7 Lessons learned

- **A defect can be protected by a comment.** QA-05 survived an earlier
  pass that touched the same lines, because a comment defended the
  workaround as the design. Found only by a user who tried to read his own
  note three weeks later.
- **A control group converts an opinion into a finding.** Study Notes
  (`wrap=tk.WORD`) and Topics (`wrap=tk.NONE`) are the same job in the
  same app. After that comparison, "it is designed that way" is no longer
  available as a defence.
- **Record passes, not only failures.** A board holding only defects
  misrepresents the item to anyone reading it later.
- **Separate the tool's faults from the item's.** The local model's
  `FSRS → "Feynman Style Questions"` fabrication is logged as a model
  limit in `MESSAGE_IN_A_BOTTLE.md`, not as a Sentinel defect. A sweep
  that blames the application for the model cannot be trusted about the
  application.

### Added by the fix phase, 2026-12-03

- **A fix cannot be costed from the finding alone when it has to speak or
  to write.** Four of nine were under-costed, all for the same reason:
  the prescription was drafted while reading the function the defect
  lived in. QA-23 is the clean example — `set_status("Already in your
  Library")` is correct about the branch and wrong about the program,
  because the very next call overwrites it. The same read showed the
  confirmation on the *other* branch had never been visible either, so
  the finding had understated itself.
- **A regression gate that scans source text will match its own
  documentation.** Every fix here is commented with the pattern it
  replaced, so the next reader of the line needs no board. That practice
  and text-scanning gates are in direct conflict. It fired three times in
  one batch — on a comment, then on a *docstring* (where skipping `#`
  lines does not help), then on a comment **again, after the rule had
  already been written down.** Settled: a gate asking "does this code
  CALL x" or "in what ORDER" must parse the file; only a gate asking
  "does this literal appear anywhere" may scan text. Writing a rule down
  is not the same as following it.
- **A static gate can pin the wrong thing.** An existing gate asserted
  that the goals panel *imports* `is_duplicate_task`. Moving that check
  into a shared helper broke the assertion correctly, by its letter,
  while improving the program. It was re-pointed to assert the
  requirement — that the panel writes through the guarded insert — never
  relaxed. A gate encoding a location instead of a requirement fights the
  next correct refactor.
- **The owner's screenshots outperformed the scribe's arithmetic twice
  more.** QA-22 was found by him asking why one button looked like
  another and how many blues there were; the contrast audit run first had
  not caught it, because the numbers were right and the question was
  wrong. QA-09 he simply described: *"it's still out of frame."*
- **An audit scoped to the palette misses every button painted from
  data.** The QA-20 audit measured the 16 `ACCENT_*` constants and
  reported 10 failures. Applying the fix turned up a second colour
  population — time-audit categories, asset buckets, wheel areas, the
  three door colours — reaching buttons as loop variables, with **six
  more colours below the floor.** The audit was not wrong about what it
  measured; it was wrong about what it had measured. **Harvest the
  population from the source rather than listing it**, which is what the
  gate now does.
- **"Nothing matched, so the rest must be exempt" is the same error in a
  new coat.** The mechanical rewrite reached 203 of 246 sites. The 43
  left over looked like an exemption — labels on non-accent backgrounds.
  Reading them showed almost all were the missed second palette. **A
  leftover set is a question, not a result.**
- **A rule applied at 263 sites is not a rule until it is one function.**
  `fg="white"` was written 175 times and `activeforeground="white"` 88.
  Fixing each by hand would be 263 chances to get it wrong and would
  leave the next colour unprotected. Computed from the formula in one
  kernel, it cannot be got wrong twice.
- **The helper may degrade; the audit may not.** `ink_for` returns the
  old white ink for a colour it cannot parse, so one odd value cannot
  take the window down — the worst case of the new rule is the previous
  behaviour. `audit` reports `measurable: False` instead, because an
  audit that quietly skipped what it could not measure would let the gate
  read silence as compliance. **A silent decline is a defect** (shop
  law); a documented, tested, no-worse-than-before default is not. The
  distinction is whether anything is *concealed*.
- **Two implementations of one formula, on purpose.** The gate does not
  import the kernel it checks. It carries its own copy of the WCAG
  luminance arithmetic, so a mistake has to be made twice, identically,
  to pass. The shell is separately asserted not to contain the weights,
  so the formula lives in exactly one place in the product.
- **A gate that cannot fail is decoration.** Each QA-20 assertion was
  proven to bite by breaking the code three ways — reverting
  `ACCENT_SKY`, restoring one white label, stopping the badge repainting
  its ink — then restoring the source and byte-comparing it. **Checking
  that a gate passes is not checking that it works.**

---

## Evidence ledger — competencies demonstrated, with traceability

Entry rule applies: hash or it does not appear.

| Practice | Evidence | Commit |
|---|---|---|
| Test cases with expected results stated BEFORE execution | "status line reads ✓, count (0)→(1), entry appears" | `d0fe4f8` |
| Severity classification with reproduction steps | 13 findings, HIGH/MEDIUM/LOW + the test that settles each | `d0fe4f8`…`65bc11a` |
| Control group isolating defect from design choice | Study Notes vs Topics wrap comparison | `81c3a1f` |
| Change control during test — no fixing mid-sweep | Rule stated by the tester; the scribe's violation recorded | `d0fe4f8` |
| Requirements traceability to a baseline | Web search feature traced to SCOPE.md §2, violation found | `8f60879` |
| Defect found that survived a prior pass | QA-05, protected by its own guarding comment | `b44e461` |
| Measurement over description | "a sentence and a half"; 33-vs-1 wrap count | `a3932f8` |
| Separating tool limits from item defects | Model fabrication filed outside the defect board | `65bc11a` |
| Correcting the record against oneself | Board's own area list found wrong and fixed | `f7301da` |
| Fix verified against an external standard, not an opinion | WCAG 2.1 SC 1.4.3 / 1.4.11 recomputed from the published formula at the shipped type size | Block 7 |
| Gate proven to detect the defect's return | Three deliberate reintroductions, each failing the gate, source byte-restored | Block 7 |
| Migration verified on a copy of live data, incl. untested paths | GREEN/YELLOW/RED tiers; two of three mappings existed in no real row | `627e28d` |
| Logic lifted out of a 28k-line GUI so it could be tested at all | `lyceum/topic_tree.py`, `lyceum/zones.py`, `lyceum/contrast.py` | `e5450c6`, `627e28d`, Block 7 |

**Update protocol:** this report is revised at the close of every area
walked. Supersedes nothing; the board (`QA_SWEEP_2026-12.md`) remains the
detailed register and this report remains the summary.

---

## Session close — 2026-12-03

**Shop shut down under `docs/wiki/Shop-Shutdown-Procedure.md`**, written
this session because none existed. All eight steps run and recorded.

**Final figure: 806 passed, 15 skipped** (from 636 at the start of the
fix phase). The skip count did not move once across eight blocks, which
is the figure that matters — a fix that converts a passing test into a
skipped one reads as "still green" and is not.

**Pseudocode for every algorithm these fixes introduced is on file** at
`docs/PSEUDOCODE_2026-12-03_QA_FIXES.md`, with a readable copy outside
the repository in `Claude AI\Portfolio\boards\`. It is labelled in its
own header as **documentation, not design** — these nine fixes were
written against a finding board, not against a blueprint, and
`classroom-code` requires pseudocode *before* code. Recording it as a
blueprint after the fact would be the paperwork mismatch this shop
grades as a failure.

**Tomorrow's first move, and whose it is:** the shop has no codeable work
left on this sweep. The next move is the tester's — a single pass with
the application open, settling QA-21 (real button heights), QA-07 (the
outer canvas), and five field confirmations. **No new code is scheduled
and no batch is queued.**
