# Former Bugs & Regressions

*A documented history of notable defects that were found and fixed, each named
with the computer-science concept behind it and the guard now in place. This is
deliberately framed the way a professor would: a bug is only "fixed" when you can
**name the failure mode** and **show what prevents its return**.*

Commit hashes are clickable into the repo. Reviewed 2026-06-27 against `aea48c8`.

---

## 1. Thread-safety race: the vanishing highlights
**Commit [`99950c3`](https://github.com/coconuthead-Sentinel-core/sentinel-forge-personal-development/commit/99950c3) — "Thread Safety Fix"**

- **Symptom:** when the AI assistant auto-read its reply aloud, the brand-new
  follow-along highlights were cleared *instantly*.
- **Concept — race condition / shared mutable state across threads.** Two
  asynchronous flows touched the same highlight tags: the new read-aloud worker
  painting highlights, and a *previous* worker's teardown still in flight,
  clearing them. Because GUI state was being mutated from more than one timeline,
  order of execution was non-deterministic — a classic data race.
- **Fix & guard:** serialize the hand-off so a stale clear cannot run after a
  fresh paint, and route all highlight mutation through the UI thread via
  `root.after(...)`. See the **threading model** in
  [Architecture §3](Architecture.md#3-the-concurrency--threading-model). Related:
  [`e7ba4ae`](https://github.com/coconuthead-Sentinel-core/sentinel-forge-personal-development/commit/e7ba4ae)
  made the auto-reader reuse `_ftb_read_toggle` directly so there is **one**
  highlight engine, not two competing code paths.

## 2. Off-by-one / stale index: unhighlighted AI responses
**Commit [`bcdcfdf`](https://github.com/coconuthead-Sentinel-core/sentinel-forge-personal-development/commit/bcdcfdf) — "Fix tk.END usage…"**

- **Symptom:** AI responses appeared but were never highlighted.
- **Concept — boundary error against a moving target.** In a Tk `Text` widget,
  `tk.END` resolves to the *current* end of the buffer **at evaluation time**.
  The code captured `tk.END` and then wrote more text, so the saved index now
  pointed *before* the newly inserted response — the highlight range covered
  empty space. This is the GUI cousin of an off-by-one / TOCTOU (the index was
  valid when read, stale when used).
- **Fix & guard:** compute the highlight bounds from the actual inserted span
  rather than a pre-captured `tk.END`. Anchor indices to the text you just wrote,
  not to a sentinel that drifts.

## 3. Unhandled exception in an iteration loop: TTS halts after one chunk
**Commit [`85906f5`](https://github.com/coconuthead-Sentinel-core/sentinel-forge-personal-development/commit/85906f5) — "Fix continuous TTS reading halting after a single chunk…"**

- **Symptom:** continuous read-aloud spoke the first sentence, then stopped.
- **Concept — an exception escaping a loop body terminates the loop.** Computing
  the next chunk's text-widget indices could raise `tk.TclError` (out-of-bounds
  indexing) on certain inputs; the unhandled exception broke out of the
  read loop, so iteration died after chunk one.
- **Fix & guard:** bounds-check before indexing and handle `TclError` inside the
  loop so a single bad chunk is skipped, not fatal. **Robustness principle:** a
  long-running loop over user data must treat a single malformed item as
  recoverable.

## 4. Parser/encoding error: newlines break text-to-speech
**Commit [`d0917be`](https://github.com/coconuthead-Sentinel-core/sentinel-forge-personal-development/commit/d0917be) — "Fix text-to-speech parser error with newlines"**

- **Symptom:** passages containing newlines failed to speak.
- **Concept — unescaped control characters crossing a process/quoting boundary.**
  Text handed to the speech subprocess was not safely quoted/escaped, so embedded
  newlines corrupted the command the TTS engine parsed.
- **Fix & guard:** sanitize and safely quote text before it crosses the
  subprocess boundary (`_ps_single_quote` and friends). This is the same class of
  problem as injection — **never build a command string by naive concatenation of
  untrusted text.** It also motivated fix #5.

## 5. Command-line length limit (ARG_MAX)
**Commit [`8dca41d`](https://github.com/coconuthead-Sentinel-core/sentinel-forge-personal-development/commit/8dca41d) — "Bypass command-line length limits using a temp file…"**

- **Symptom:** reading a large selection aloud failed outright.
- **Concept — OS limit on total command-line length.** Every operating system
  caps the size of a process's argument vector (Windows `CreateProcess` ≈ 32 KB
  for the command line). Passing a whole chapter as a CLI argument blew past it.
- **Fix & guard:** write the text to a **temporary file** and pass the *path* to
  the TTS engine. **Lesson:** bulk data belongs in a file or stdin pipe, never in
  `argv`.

## 6. Non-atomic deletes (ACID violation)
**Commit [`d92afb3`](https://github.com/coconuthead-Sentinel-core/sentinel-forge-personal-development/commit/d92afb3) — "DB: add transaction() primitive; make parent/child deletes atomic"**

- **Symptom (latent):** several deletions ran as **two independently
  auto-committed statements**. A crash *between* them could orphan child rows or
  half-delete a record.
- **Concept — Atomicity, the 'A' in ACID.** A logical operation made of multiple
  statements must be **all-or-nothing**. Two separate auto-commits are two
  separate transactions, so the in-between state is observable and corruptible.
- **Fix & guard:** the `transaction()` context manager (commit on success,
  `ROLLBACK` on any exception) now wraps four parent/child delete units. Locked
  in by **`tests/test_transactions.py`**, which proves both halves: a clean unit
  persists *all* statements, and a mid-unit exception rolls back to **zero** rows.
  See [Database Schema](Database-Schema.md#the-transaction-primitive--acid-atomicity).

## 7. Syntax error in a `for…else` construct
**Commit [`d00ef47`](https://github.com/coconuthead-Sentinel-core/sentinel-forge-personal-development/commit/d00ef47) — "Fix syntax error in for-else loop"**

- **Concept — Python's `for…else` is widely misread.** The `else` runs when the
  loop completes **without `break`**, not "if the loop was empty." A
  misunderstanding here produced a syntax/logic error.
- **Guard:** the project now runs **`py_compile`** as a pre-commit smoke check so
  a syntax error can't reach `main` (the build paperwork records "py_compile
  clean" on the DB-atomicity commit).

---

## Cross-cutting lessons baked into the codebase

These recurring fixes hardened into standing rules — apply them to all new code:

1. **UI mutation only on the UI thread** (`root.after`); workers compute, they
   don't paint. *(bugs 1, 2)*
2. **Index against the text you actually wrote**, never a sentinel that moves.
   *(bug 2)*
3. **Loops over user data swallow per-item failures** and continue. *(bug 3)*
4. **Escape/quote everything crossing a process boundary**; bulk data goes in a
   file, not `argv`. *(bugs 4, 5)*
5. **Multi-statement DB work is atomic or it doesn't ship** — wrap it in
   `transaction()`. *(bug 6)*
6. **`py_compile` is the floor**; tests are the ceiling. *(bug 7)*

## How to add to this page

When you fix a bug, append an entry with: **symptom → named CS concept →
fix & guard → commit link**. If the bug was a logic error in the functional
core, add a **failing-then-passing unit test** and cite it here — that is what
turns "fixed" into "can't regress." See [Testing & QA](Testing-and-QA.md).


## July 2026 — the "silent sweep" regression batch

Three regression families traced to the post-v0.9 refactor commits
(`2f08bfb`..`8e70f8e`), all sharing one root pattern: **failures hidden
inside bare `except: pass`.**

1. **Save-widget sweep orphans.** A cleanup removed Save/Delete buttons
   project-wide but left the save functions with nothing calling them —
   7 dialogs (Scoreboard editor, V2MOM, Daily 10 Goals, Session-End
   handoff, Glossary editor, Goals worksheet, block dialogs) accepted
   typing and silently kept nothing. Fix: buttons restored; Daily 10
   also gained an in-window ✓ confirmation + auto-close (a save the
   user can't SEE reads as broken).
2. **Read-aloud silence.** Piper playback was swapped from stdlib
   `winsound` to `pyaudio` inside `except: pass`; PortAudio raises
   OSError -9999 on this hardware, so every read highlighted in
   silence. Fix: winsound restored (the stop paths still expected its
   `SND_PURGE`); playback errors now surface as error events.
3. **Constructor-tuple pady crashes.** Seven `tk.Label(..., pady=(12, 2))`
   constructor tuples (glossary editor, folder + time-block dialogs)
   raised `bad screen distance` and aborted those windows half-built —
   the codebase's oldest recurring trap, now swept project-wide.

**Standing lesson:** when the user says "X doesn't work," grep for a
swallowed exception near X first, and check `voice_debug.log` for
anything voice-related. And after any large pulled refactor, verify the
audio/UI paths **on the real hardware** before trusting them.

---

### 2026-07-12 — Study-panel UI sweep (two display bugs)

4. **A−/A+ scaled the navigation lists, not just the reading text.**
   `_apply_study_legibility` pushed the reading font size onto the
   Topics/Glossary/Commentary index **listboxes** as well as the read
   panes, so sizing text up enlarged the lists until their rows clipped
   off-screen and became unreadable — while the **Journal list never
   showed the bug because it was already exempt** from that loop. Fix:
   scale only the reading panes (`_glossary_definition_widget`,
   `commentary_area`); leave the four nav lists at a fixed, compact size.
5. **Delete-topic confirm dialog ballooned off-screen.** A topic whose
   *title* was a whole pasted AI reply was interpolated verbatim into
   `messagebox.askyesno("Delete topic?", …)`, so the modal grew tall
   enough to push its Yes/No buttons past the screen edge — leaving it
   "stuck open." Fix: collapse the title to a 60-char single-line preview
   before formatting the message.

**Standing lesson (added):** any user-supplied string interpolated into a
messagebox or a fixed-height widget must be length-capped — a title/name
field can hold an entire pasted document. And accessibility font-scaling
must target reading surfaces only, never navigation indexes.

### 2026-07-25 — Glossary entry dialog: no right-click paste

Owner QA (screenshot evidence): text copied in the Library could not be
pasted into a new Glossary entry — the dialog's Term and Definition
fields were the one input form that never received the app-wide
right-click clipboard menu. The Commentary entry dialog, written by
mirroring the glossary one, had mirrored the omission. Fix: attach the
existing `_attach_clipboard_menu` helper to all four widgets (standard
🧹 Clear included). Regression gate: `tests/test_clipboard_wiring.py`
statically asserts (ast scan, headless) that both dialog builders call
the helper at least twice — the wiring can no longer be dropped
silently. Lesson: a hand-applied cross-cutting affordance always leaves
a straggler, and copied dialogs copy omissions — gate the pattern, don't
trust the sweep.

### 2026-07-25 — Entry dialogs: pasted text had no way to be saved

Owner UAT of the same-day clipboard fix found the next link in the
chain broken: text pasted into the Glossary/Commentary Add dialogs
could not be committed. Three causes stacked: `grab_set()` froze the
floating toolbar (modal grab), the dialogs' own Save row was packed
after the expanding body so short windows clipped it off-screen
(probe: at 150px the button sat 70px past the edge), and the toolbar's
find-a-save-button fallback skipped all Toplevels while these dialogs
keep Save in a frame beside the field — the Toplevel being the only
shared ancestor. Fix: no grab, bottom-first button rows, fallback skips
only the root Tk (the <80-widget guard bounds the search). Lesson: a
workflow is only fixed when its LAST step works — QA the full path
(copy → paste → save), not the step that was reported; and pack button
rows bottom-first, always (the `_prompt_for_text` law, now gated in
`tests/test_clipboard_wiring.py`).

### 2026-07-25 — Green ➕ Add never reached the study sections

Third link in the same QA chain (paste → save → add): the toolbar's Add
dispatch had handlers for six panels but none for Topics, Glossary, or
Commentary — qa_debug.log had recorded `ftb-add: fell through` three
times across two days, a defect self-reporting in the breadcrumbs while
nobody read them. And the commit path for an open entry dialog relied
on a heuristic button search that missed in the field even after being
widened. Fix: the deterministic hook pattern — dialogs register their
save() as `_ftb_inline_input` while open; ➕ and 💾 both honor it; a
new `_study_add_from_toolbar` opens the right section's entry box when
nothing is open. Lessons: (1) read the breadcrumbs FIRST — the log had
the diagnosis before the ticket was filed; (2) when a heuristic misses
twice, stop widening it and replace it with explicit registration —
search is a guess, a hook is a contract.

### 2026-07-25 — Ghost tab: the workspace's memory outlived its window
(Caught in the foreman's self-audit, before the owner ever saw it.)
`_study_active_tab` persists after the Study workspace closes — the
window handle is nulled, the tab key is not — so any toolbar dispatch
keyed on the tab alone acts on a ghost. The day's new Add route would
have opened entry dialogs from anywhere in the app; the older save/
remove handlers survive only because touching a dead widget throws
TclError and they decline by accident. Fix: the Add route checks
`_study_win.winfo_exists()` first; the trap is written into
Rebuild-Blueprint §11 and gated in tests. Lesson: state that OUTLIVES
its owner is a memory, not a state — every consumer must check the
owner is alive, and "it works because it crashes quietly" is a bug
with good luck, not a design.

### 2026-07-25 — Topics undeletable: the selection was a single stolen token

The owner's clear-the-dashboard test stalled on Topics alone. Tk's
default `exportselection=1` exports a listbox's selection to the
app-wide selection token — one owner at a time — so clicking the
entries list or the compose pane silently deselected the chosen topic,
and the toolbar 🗑 declined on an empty `curselection()`. Topics, with
two listboxes plus a paste pane in one tab, was the most exposed
section. Companion defect: the delete confirms had no `parent=` and
could open behind the Study window, making Delete look dead. Fix:
`exportselection=False` on the four CRUD listboxes; parented confirms;
a real-Tk test demonstrating steal-vs-survive; static gates on both.
Lesson: a "nothing happened" bug is usually a PRECONDITION quietly
false (selection gone, dialog hidden) — instrument the decline path,
and never trust a 1980s default in a multi-pane UI.

### 2026-07-26/27 — The invisible skyline (invisible-state mark #10)

The owner restarted twice and reported the described mural absent; the
code was correct and the owner was correct — the VALUES were wrong.
Sky bands measured 1.17:1 against the window (invisible); the vignette
palette had been tuned against BG_DARK while its canvas sits on
BG_PANEL. Geometry probes counted shapes and passed; only the owner's
eyes could see contrast (shop Law 6, proven a second time). Fix:
palette lifted to named constants and re-tuned against the TRUE
canvas of each drawing; a computed contrast gate now measures every
mural color vs its actual background. Lesson: an artwork has a
precondition too — sufficient value separation — and "drawn" is not
"visible"; measure the light, not just the geometry.

## 2026-07-30 — the ghost tab default: `[init] study window build: 'reader'`

- **Symptom:** every app start printed `[init] study window build:
  'reader'` to stderr; the study window skipped its startup
  `withdraw()`; and `_show_study_tab` with the unknown key tore down
  every tab before crashing, leaving ZERO tabs packed. A second copy
  of the same defect hid in `_load_book`: it requested the removed
  Reader tab on every book open, swallowed by a bare `except` — a
  silent decline, on the books since the Reader was removed.
- **Concept — stale reference after refactor + validate-before-mutate
  (design-by-contract).** The Reader tab was removed from the tabs
  registry, but two call sites still requested the key. The dispatch
  mutated shared state (pack_forget on all tabs) BEFORE validating its
  precondition, so the failure landed mid-teardown — the worst place.
- **Fix & guard:** `_show_study_tab` validates the key FIRST; unknown
  keys breadcrumb to `qa_debug.log` and fall back to the first
  registered tab (Law 3: declines speak). Workspace build lands on
  `study_notes`; the dead Reader request in `_load_book` retired with
  a logged decline path. Guard: `tests/test_study_tab_contract.py` —
  four static gates (no call site may request "reader"; validation
  must precede teardown; the decline must breadcrumb; the default tab
  must exist in the registry). Smoke proves startup withdraw + bogus-
  key fallback under a real mainloop.

## 2026-07-30 (later) — the hidden workspace that owned every click

- **Symptom:** with the Study workspace closed (hidden), the floating
  toolbar's Save/Add/Remove could still be CLAIMED by study tabs —
  saving into invisible panes, popping dialogs from anywhere. And four
  claimed-context handlers swallowed real failures (`except: return
  False`), so a failed journal/notes/AAR action reported as "nothing
  to save here."
- **Concept — stale state as authority + exception swallowing.** The
  close handler WITHDRAWS the window (never destroys, by design), so
  `_study_active_tab` and its widgets outlive the visible window; a
  context test keyed on the tab alone treats a memory as a state
  (Blueprint §11). Swallowed exceptions convert "claimed and failed"
  into "unclaimed" — a category error that misroutes the chain.
- **Fix & guard:** one seam, `_study_workspace_visible()` (exists AND
  normal/zoomed; half-dead probes breadcrumb), fronting all five
  tab-based context tests and the add route. All claimed-context
  failures now `_qlog` + honest ⚠ status + stop the chain (Law 3).
  Gates: `tests/test_ftb_decline_gate.py` (line-based except-swallow
  scan), tab-claim scan in `test_study_tab_contract.py`, AST guard
  checks in `test_clipboard_wiring.py`. Lesson paid for en route: the
  first version of the decline gate used a backtracking-prone regex
  that spun for minutes on the 18k-line source — rewritten as a
  line-based scan; pattern-match complexity is part of a gate's
  design, too.

---

## 2026-11-17 — "Already up to date" from a station whose fetch had just failed

**Class:** a decline that reads like a success — the same family as the
red-plum "precondition quietly false", but one level up, in the tooling
rather than the app.

**What happened.** Bringing the laptop station forward 109 commits,
`git fetch origin` failed twice:

```
fatal: early EOF
fatal: fetch-pack: invalid index-pack output
```

The very next command, `git merge --ff-only origin/main`, reported
**"Already up to date."** It was not. That station's *cached* `origin/main`
ref still equalled its own stale HEAD, so the merge was perfectly correct
about a remote-tracking ref that was four months out of date. Taking git at
its word would have produced a false report: a station declared synced that
had not moved a single commit.

**Root cause.** `merge --ff-only origin/main` tests the local *cache* of the
remote, not the remote. A failed fetch leaves that cache intact, so the two
commands together form a silent-success path: the failure is printed, the
success is printed after it, and the second one looks like the conclusion.

**The fix used.** Fetched from the OneDrive repository over local disk
instead of the network (same objects, no pack transfer), then verified by
hashing `sentinel_personal_development.py` at every station rather than
reading a reassuring sentence.

**Rule earned — foreman practice, enacted 2026-11-17 under the owner's
clear-the-board order.** *Never accept "Already up to date" from a station
whose fetch just failed.* Check the tracking ref against the remote you
actually trust, and confirm a sync by hash, never by message. Promoting this
into the user-level `shop-defect-laws` skill is the proprietor's call —
standing rules at that level are his to set; this page records it as shop
practice in the meantime.

**Lesson, stated the way the shop states them:** a tool that reports success
about the wrong question is more dangerous than one that errors, because the
error at least stops you.

## 2026-12-10 — Compact session controls

- **Observed.** The Wheel could extend past the viewport (punch #22), and
  the separate Session End form could hide the next-task field and save row.
- **Cause.** Long forms shared their window height with fixed controls.
  The standalone Wheel and handoff needed a scrolling body.
- **Fix and guard.** [`7f18de0`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/commit/7f18de0)
  gives the compact Wheel and handoff scrollable bodies and leaves the
  handoff buttons visible. Windows QA reached Save snapshot at 600 × 480
  and Save handoff at 460 × 360. The [scroll tests](../../tests/test_scrollfit.py)
  guard the underlying geometry rule. The punch list tallies the Wheel and
  the separately observed handoff under clipped and unreachable controls.

## 2026-12-10 — Save confirmation must follow persistence

- **Bill Sentinel.** The payment update could complete without evidence of
  the intended row change. [`7877a45`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/commit/7877a45)
  requires an exact date readback before showing success. Windows QA
  injected an error and a write that affected no rows.
- **Session handoff.** The JSON writer swallowed file errors while the form
  reported success and closed. [`7f18de0`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/commit/7f18de0)
  saves by atomic replacement and leaves the form open if saving fails.
  Windows QA reproduced a file-lock error, then verified a successful retry.
- **Regression check.** Exercise a failed write and a successful retry from
  the same screen, using temporary data. Reopen the record to verify it.

## 2026-12-10 — New-goal Save reported failure after the row existed

- **Observed.** Save on a new goal stored the row, then a "Could not save
  goal" dialog reported `cannot access local variable 'today' where it is
  not associated with a value`.
- **Cause.** Unbound local. `today` and `_subst` are assigned only after
  `add_text_to_matrix_quadrant` returns true. The status text after that
  branch formatted both names on the false return, and the save handler's
  outer `except` presented that as a failed save. The Planner write was
  already skipped; the dialog was the defect.
- **Fix and guard.** [`04c4feb`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/commit/04c4feb)
  names the saved goal id, says the Matrix carry did not land, and does
  not read the planner day. The three
  success sentences are unchanged. `tests/test_goal_matrix_decline.py`
  clicks the real Save button against `temp_study_db()` and isolated
  sidecars. It failed on the original code with that dialog, then passed
  (`Ran 2 tests in 44.914s` OK), including the path that still writes the
  Matrix body and one planner row. Owner screen check pending. Not a
  recurrence of the save-confirmation class: that class reports success
  before a write; this one reported failure after a write that had
  already committed.

---

## 2026-12-18 / 2026-12-19 — Session Breadcrumb Trail (Toolbar, Rooms, & Piper Voices)

*Recorded so any engineer or assistant stepping in as Shop Foreman has the full root-cause history and regression guards in one place.*

### Floating Toolbar Five-Group Schematic Rebuild (`e35b5bb`)
- **Symptom:** The toolbar rendered as an ungrouped strip with plain titles over old widgets instead of matching the approved five-group schematic (`Dictate`, `Read`, `Voice`, `Text`, `Actions`), and clipped controls when undocked.
- **Cause:** Layout geometry was scattered inline with no pure wrapping kernel and deferred finalization on undock.
- **Fix and guard:** Extracted pure layout kernel `lyceum/toolbar_layout.py` (whole-group wrapping at 2 rows / 3 rows), rendered crisp rounded group borders, dropdown pills, and glowing beacon lamps, and finalized undocked geometry synchronously. Guarded by `tests/test_toolbar_groups.py`. Owner live UAT: **PASSED**.

### First-Screen QA Batch `Q1`–`Q23` (`82f5b64`)
- **Symptom:** Bright green/gold/cyan buttons showed low-contrast white text (`_ink()` passed `"white"` instead of `"#ffffff"` to `contrast.ink_for()`); `Session End` held `grab_set()` freezing the floating toolbar; leftover archiving lacked a viewer/restore path; `Session notes` lacked a scrollbar and toolbar-Save flush; clicking read-only `Last session` left dictation silently dropping words; `Timer (min): 25` started an invisible background clock with no Stop button.
- **Fix and guard:** Fixed `_ink()` hex white parameter, replaced `Session End` with a non-modal 3-box form matching `Last session`, built Option B Real Archive (`archived_work` viewer + atomic restore/delete), added read-only mic guard (`is_writable_mic_target`), unified the 7-tab room bar, and replaced the phantom timer with an optional visible Focus Timer on the Priority Table. Guarded by `tests/test_qa_batch_2026_12_18.py`. Owner live UAT: **PASSED**.

### Round 2 QA Batch `Q24`–`Q31` (`1143bf9`)
- **Symptom (Piper silent highlight, `Q24`):** Selecting Piper Amy or Ryan highlighted text on screen with zero sound.
- **Cause (`Q24`):** HuggingFace `resolve/main` upgraded voice configs to Piper `1.5.0` with multi-codepoint vowel-cluster keys (`"aɪ"`, `"aʊ"`), causing bundled `piper.exe 2023.11.14-2` to abort immediately (`exit -1073740791`), while `_ftb_read_toggle()` discarded `stderr=subprocess.DEVNULL` and silently kept highlighting.
- **Symptom (Rooms, sliders & hubs, `Q25`–`Q31`):** City Gates slider handles blended into the dark track; nudge flashers left `Plan`/`Track` stuck pink/purple; three duplicate doors led to Matrix while Matrix/Planner cluttered the Study bar; `Treasury` froze at a narrow width leaving 60% blank space on maximize; Purpose and Scoreboard consumed the top half of every dashboard tab.
- **Fix and guard:** Pinned `lyceum/tts_voices.py` to `resolve/v1.0.0`, added `voice_config_compatible()` auto-repair in `scripts/install_tts.ps1`, captured Piper stderr with automatic SAPI fallback, styled raised high-contrast City Gates slider thumbs + `N / 10` badges, unified `_pulse_button` restoring `_base_bg`, removed `Begin Session ▶` and moved `Priority Table` / `Weekly Schedule` out of `Study` into dedicated `Plan` windows, unified `Plan` / `Treasury` / `Track` onto responsive bordered cards, and scoped Purpose/Scoreboard inside `Check-In` only. Guarded by `tests/test_qa_batch2_2026_12_18.py` + `tests/test_tts_voices.py`.

### Round 3 QA Batch `Q32`–`Q33` (`4f413a0`)
- **Symptom:** Piper voices sounded like garbled "running water" on large pasted AI blocks and spoke `"asterisk-asterisk"` / emoji names out loud.
- **Cause:** `normalize_for_speech()` passed raw `**bold**`, `*italics*`, `—`, `→`, and emojis to `espeak-ng` (with `**` glued to periods breaking sentence boundaries), and `Entire text` sent oversized 500–1,000+ phoneme blocks to VITS, collapsing `en_US-ryan-medium` to `4.85 words/sec` (~291 WPM).
- **Fix and guard:** Added speech-only Markdown/emoji cleaning in `lyceum/text_norm.py`, added `piper_utterances()` sentence splitting (`<= 220` chars, `--sentence_silence 0.25`) in `lyceum/reading.py` wired into both `_ftb_read_toggle()` and `_speak_piper()`, and added `v1.0.0`-verified British voices `en_GB-cori-medium` (`Cori (UK Female)`) and `en_GB-alan-medium` (`Alan (UK Male)`). Guarded by `tests/test_text_norm.py`, `tests/test_reading.py`, `tests/test_tts_voices.py`, and `tests/test_qa_batch3_voices_2026_12_18.py`.
- **Owner live UAT (2026-12-19):** `Cori (UK Female)` (Teal / Entire text), `Alan (UK Male)` (Yellow / Sentence), and `Amy (US Female)` (Indigo / Word, Entire text at Faster, Sentence at Slower) all **PASSED 100%** with zero garbling. Live testing on `Ryan (US Male)` passed all English prose and isolated one remaining edge case: raw pasted Markdown/file URLs containing spaceless UUIDs (`Q34`, boarded on the Shop Punch List for Batch 4).
## 2026-12-10 — Study Reader sash callback outlives destroyed window

- **Symptom.** Destroying a withdrawn Study `Toplevel` within 150 ms while the
  `root` Tk interpreter survived caused Tcl to report a background error
  (`invalid command name "..._place_reader_sashes"`), and repeated layout calls
  queued duplicate `after` timers on `root` while polling hidden panes
  indefinitely.
- **Concept — stale callback lifetime + unbounded timer re-scheduling.**
  `body.after(150, self._place_reader_sashes)` registered a Tcl command on the
  child `PanedWindow` (`_tclCommands` deleted on `body.destroy()`) while leaving
  the Tcl `after` timer alive on the interpreter, with no `<Destroy>`
  cancellation and no deduplication.
- **Fix and guard.** `BookReader._place_reader_sashes` now cancels any prior
  sash timer before scheduling on the surviving `root`, cancels on `body`
  `<Destroy>`, stops polling when unmapped or past bounded retries, and binds
  `<Map>` / `<Configure>` (scheduling `after_idle` + `update_idletasks`) so
  usable defaults (~62% / max(160, 30%)) apply when mapped or reopened. Covered
  by [`tests/test_reader_sash_lifecycle.py`](../../tests/test_reader_sash_lifecycle.py);
  full suite and owner Windows QA pending on `antigravity/reader-sash-lifecycle`.
