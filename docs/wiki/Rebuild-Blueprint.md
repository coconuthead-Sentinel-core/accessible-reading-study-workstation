# Rebuild Blueprint — the house plans for Sentinel Forge

> **Purpose:** disaster-recovery seed file. If every line of code were
> lost, this document + `Database-Schema.md` + the README is enough to
> reconstruct the product. Everything below is **pseudocode and
> blueprint** — not runnable, deliberately language-portable. It would
> all have to be recoded — but recoded in *days instead of months*,
> because the decisions are already made and written down.
> Maintained by the assistant; checked during README reviews.

_Blueprint drawn 2026-07-11 from the as-built structure (commit
`33f16f71`, 172 tests green)._

---

## 1. The lot and square footage (what you're building)

| Measure | As built |
| --- | --- |
| Shell | ONE Python/Tkinter file, ~24,000 lines (`sentinel_personal_development.py`) |
| Functional core | `lyceum/` package, ~20 modules, zero Tkinter imports |
| Foundation | One SQLite file, ~40 tables, additive-only migrations |
| Tests | 172, all headless (temp DBs, injectable clocks) |
| Data on disk | `Books/` folder of .md excerpts + `.meta.json` sidecars; `HANDOFF_STATE.json` |
| Utilities | Ollama (llama3.2:3b) via loopback; Piper TTS binaries in `tts/`; faster-whisper |
| Bill of materials | faster-whisper, sounddevice, numpy, noisereduce, python-docx, pypdf, beautifulsoup4, send2trash, tkinterdnd2, openpyxl, fsrs |

**The prime directive of the lot:** local-first. No cloud APIs, no
keys. Files never leave the laptop; "delete" always means "move to
archive."

## 2. The foundation (pour this first)

SQLite + one atomic primitive. Everything stands on it.

```pseudocode
module study_db:
    STUDY_DB = local_appdata / "study.db"       # live DB is LOCAL,
    snapshot_to_onedrive_on_init()              # backup is synced

    function connect():
        con = sqlite.connect(STUDY_DB)
        con.execute("PRAGMA foreign_keys = ON")
        return con

    contextmanager transaction():
        con = connect()
        with con:            # commit on success, ROLLBACK on exception
            yield con
        con.close()

    function init_schema():
        executescript(SCHEMA)   # every statement CREATE ... IF NOT EXISTS
        # additive-only law: never ALTER existing columns; new features
        # get new tables. Old databases must upgrade in place, silently.
```

**Inspection rule:** any multi-statement write MUST go through
`transaction()`. The FSRS review loop is the reference example (§6).

## 3. The load-bearing wall (do not cut into it)

**Functional core / imperative shell.** One wall separates the house:

```pseudocode
lyceum/          # THE CORE: pure logic, no UI imports, no wall-clock
    every function that touches "now" takes now: datetime = None
    every module unit-testable headless
shell (one file) # THE SHELL: Tkinter windows, buttons, threads
    reads/writes ONLY through core functions
    owns all widgets, all event bindings, all after() scheduling
```

Everything hard that ever happened in this house happened when
something leaned on this wall wrong (UI-thread file I/O, swallowed
exceptions). Rebuild rule: **write the core module + its tests before
its window.**

## 4. The electrical system (threading — how power moves)

```pseudocode
MAIN THREAD: owns Tk. mainloop() runs always. NEVER blocks on I/O.

WORKER PATTERN (the only approved circuit):
    on user action:
        capture inputs from widgets            # main thread
        Thread(target=work, daemon=True).start()
    function work():                           # background
        result = slow_thing()                  # model call, file move, TTS
        root.after(0, deliver, result)         # ONLY way back to the UI
    function deliver(result):                  # main thread again
        update widgets, refresh lists, set status

FUSES (lessons paid for):
    - after() from a worker silently dies without a running mainloop
      → all headless tests must run a real mainloop
    - never call winfo_children() on a possibly-dead widget unguarded
    - bare `except: pass` around a feature = a fuse that hides fires;
      every failure must surface somewhere visible
```

## 5. The plumbing (how data flows through the house)

```pseudocode
READING PIPE:  book file → parser (docx/pdf/md/txt/rtf/html, each
               try/except-optional) → text_area → highlight tags

EXCERPT PIPE:  selection → .md with YAML front-matter
               {doc_id, zone GREEN/YELLOW/RED, cognitive_load 1-10,
                source_book, timestamp, tags[]}
               + sidecar <file>.md.meta.json → Books/ (OneDrive-synced)

CONTEXT PIPE (feeds the small local model — the model never touches
network or disk itself):
    retrieval: score(text, query_terms) → rank docs → top passages
               capped ~6000 chars   # lyceum/local_context pattern
    sources:   library index (cached by path+mtime) | OneDrive index
               (same, repo-dirs pruned) | attachment | web search
               (DuckDuckGo lite, stdlib urllib)
    combined context string → ollama.chat(system + context, num_ctx=2048)
               # num_ctx pinned: default 128K tries to allocate ~15 GB

SESSION PIPE:  start goal/notes → HANDOFF_STATE.json → next-session
               roundup   # the cross-session memory loop

VOICE PIPES:   mic: sounddevice 16k mono → faster-whisper (Fast/
               Accurate/Best = base/small/medium.en) → target widget
               tts: text → normalize_for_speech() → piper.exe → wav →
               winsound.PlaySound (SYNC; stop = SND_PURGE)
               # NOT pyaudio — PortAudio dies on this hardware
```

## 6. The rooms (one per feature wing; rebuild in this order)

**Room 1 — the Reader (living room).** Big text area, sentence/word/
paragraph highlighting with 8 colors, font/size controls persisted.
Everything else attaches to this room.

**Room 2 — the Library (study).** Scan `Books/` recursively (skip
`Commentaries/`), Treeview list + in-window reading pane with
chapters/synthetic pages (~1800 chars). Row height FROM FONT METRICS.
Buttons: `+ Add files…` and the study-hub tab jumps. Remove = archive
move, background thread.

**Room 3 — the Study workspace.** Tabs: Study Notes, AI Chat, Topics,
Glossary, Commentary, Journal, Matrix (4 quadrants + checkbox lines),
Planner (week columns). All autosaving (debounced or on-switch).

<a id="reader-sash-lifecycle"></a>

**Reader sash layout lifecycle** (compatibility Reader built inside Study).
In scope: Reader sash initialization, single-callback scheduling, destroy
cleanup, and mapped/reopen placement in `sentinel_personal_development.py`.
Out of scope: app-wide timer refactoring or packing the hidden compatibility
Reader frame in `open_study_workspace`.

```text
ON _build_tab_reader(parent):
    CANCEL any prior pending sash timer; reset sashes_placed = False
    BUILD body (horizontal PanedWindow) and right_pane (vertical PanedWindow)
    CALL _place_reader_sashes()

ON _place_reader_sashes(from_idle=False, from_timer=False, attempt=0):
    CANCEL any pending sash timer
    IF body or right_pane is missing or not winfo_exists():
        RETURN
    ENSURE lifecycle bindings (<Destroy>, <Map>, <Configure>) on body
    IF body.winfo_ismapped():
        body.update_idletasks()   # settle PanedWindow child layout before sash_place
    READ mapped = body.winfo_ismapped(), w = body.winfo_width(), h = body.winfo_height()
    IF mapped AND w >= 60 AND h >= 60:
        body.sash_place(0, int(w * 0.62), 0)
        right_pane.sash_place(0, 0, max(160, int(h * 0.30)))
        sashes_placed = True
        RETURN
    IF from_idle:
        RETURN   # wait for next <Map>/<Configure> once mapped and sized
    sashes_placed = False
    IF from_timer AND (not mapped OR attempt >= 3):
        RETURN   # stop polling while hidden; <Map>/<Configure> handles reopen
    SCHEDULE one 150 ms retry on surviving root (never body) and store timer id

ON body <Destroy> (when event.widget is body):
    CANCEL pending sash timer on root; clear bound-body, idle, and placed state

ON body <Map> or <Configure>:
    IF not sashes_placed AND body.winfo_ismapped() AND w >= 60 AND h >= 60 AND not idle_pending:
        CANCEL any pending timer; schedule one host.after_idle(_place_reader_sashes(from_idle=True))
```

**Room 4 — the Dashboard (front hall).** MDP marquee, Scoreboard
(3 lead-measure cards + marks-by-day + streaks), Idea Warehouse,
Focus Mode, Not-To-Do + hosts-file site blocker, Session Start panel.

**Room 5 — the Money wing.** ~15 calculators sharing two laws:
education-only (never execute trades) and **numbers need a picture**
(every figure gets a gauge/meter/translation). Tables: pay-first
balance, expenses, buckets, wishlist(+cooldown timestamps), holdings.

<a id="bill-sentinel-review"></a>

**Bill Sentinel review** (source `7877a45`).

```text
LOAD active bills and retain the selected row ID while the app stays open
ON selection, show the amount, exact scheduled or overdue date, and last payment
IF no payment is recorded, show the next scheduled date
IF payment covers the current due date, show the following due date
IF a manual cycle was missed, show its due date
ON Mark paid, confirm the bill and date
IF confirmed, write the date to the active row and read it from SQLite
IF readback matches, refresh that bill and show Payment recorded
IF the write or readback fails, show that the record could not be verified
```

**Room 6 — the Memory room (FSRS).** The reference core module:

```pseudocode
class SRSService(db):
    scheduler = FSRS(enable_fuzzing=False)     # determinism law
    add_card(deck, front, back, source_ref):
        reject duplicate (source_kind, source_ref)   # unique index
        store fsrs_card_json (AUTHORITATIVE) + denormalized due/state
    review_card(card_id, rating 1..4, now):
        ONE transaction:
            card = from_json; card, log = scheduler.review(card, rating, now)
            UPDATE card json + due/state/reps/lapses
            INSERT append-only review_log row      # optimizer's food
    get_due_cards(now):  due <= now, unsuspended, oldest first, LIMIT small
    sync_from_glossary(rows): idempotent import, skip existing
    resync(): rebuild denormalized cols from json  # json always wins
window: front → "Show answer" → rate 1-4 → honest "comes back in N days"
```

**Room 7 — the AI room.** Chat with context sources (§5 pipe),
📎 attach, 📄 draft-document flow (model text → parse table → real
.xlsx with =SUM() / .docx paragraphs; refusal-guarded system prompts).

**Room 8 — the floating toolbar (hallway lighting).** Dockable bar:
quality picker, 🎤 voice, 🔊 read + scope/color/speed, ➕/➖ context-
routed add/remove, ❓ step-flash tour, dock menu of open windows;
host-destroy rescue re-docks to main.

## 7. The roof (UI laws that keep the weather out)

```pseudocode
size every window:  w = min(design_w, screen_w - margin)  # ~1097×617 usable
row heights:        from font.metrics("linespace") * 1.5+, never fixed px
one primary action per screen; <= 5 major choices
tuple pady ONLY in .pack()/.grid(), NEVER widget constructors
every save/action → visible confirmation (invisible success = bug)
reading surfaces honor user font (OpenDyslexic first)
palette: BG_DARK #0f172a, BG_PANEL #1e293b, BG_INPUT #0b1220,
         accents green/red/amber/cyan/purple/slate (see constants)
```

## 8. Construction schedule (the rebuild order, with acceptance gates)

```pseudocode
PHASE 0  foundation: study_db + transaction + schema     GATE: atomicity tests
PHASE 1  Reader room + fonts + highlighting              GATE: open/read/highlight
PHASE 2  Library + excerpt pipe + archive workflow       GATE: save/scan/archive tests
PHASE 3  Study tabs + autosave                           GATE: notes survive restart
PHASE 4  Dashboard + Scoreboard + Focus                  GATE: streak math tests
PHASE 5  Voice (whisper in, piper/winsound out, speed)   GATE: on-hardware audio check
PHASE 6  Money wing                                      GATE: finance kernel tests
PHASE 7  AI room + context pipes + doc writer            GATE: end-to-end model answer
PHASE 8  FSRS room                                       GATE: the 10 spec tests (RELAY-SRS-001 §5)
PHASE 9  toolbar + tour + polish                         GATE: full suite green + wiki current
EVERY PHASE: core module + tests FIRST, window second; commit; mirror 3 ways.
```

## 9. Replacement-cost note (why this document exists)

From bare ground with only this blueprint + `Database-Schema.md` +
the README: estimated **8–12 focused sessions** to functional parity,
because every architectural decision, every trap, and every acceptance
gate is pre-answered here. Without it: months, and the traps get paid
for twice. This is the cheapest insurance in the repo — keep it
current when rooms are added.

---

## 10. The floating-toolbar control cluster (the "safe spot")

The floating toolbar is the ONE fixed command locus — same controls, same
colors, same place, docked or floating, in every panel. Intent:
zero-instruction recognition for a visual/tactile, ADHD/dyslexia learner by
borrowing universal real-world signal grammar. Updated 2026-12-17 to the
owner-approved five-group schematic (`docs/work-orders/TOOLBAR-GROUPS-2026-12-16.md`),
backed by the UI-free layout kernel `lyceum/toolbar_layout.py`.

```pseudocode
layout_kernel (lyceum/toolbar_layout.py — pure, no Tkinter):
    TOOLBAR_GROUPS = [
        (Dictate, tier=0), (Read, tier=0), (Voice, tier=0),
        (Text, tier=1), (Actions, tier=1),
    ]
    place_tiered_flow(items, strip_width, hpad, vpad):
        start new row on tier change OR when x + w > strip_width - hpad (never item 0)
        equalize height across every group in the same visual row
    group_border_geometry(w, h, label_w, label_h, radius=8):
        bottom border runs through label vertical midpoint with centered gap

build_floating_toolbar(parent):
    left rail:  2x4 dot drag grip + 1px vertical divider
    right rail: 1px vertical divider + stacked rounded pills (Tour over Undock/Dock)
                created and packed RIGHT BEFORE the wrapping body (F5)
    body (_FlowFrame, equalize_row_height=True):
        Dictate card (rounded border, bottom-center "Dictate"):
            Voice note pill (QA-03 widest state, turns red while recording)
            Quality labeled rounded dropdown pill (caption above, pure value + chevron)
        Read card (rounded border, bottom-center "Read"):
            green Read pill with solid play triangle (turns red "■ Stop" while reading)
            Scope + Highlight labeled rounded dropdown pills
        Voice card (rounded border, bottom-center "Voice"):
            Voice (sized from installed voices) + Speed labeled rounded dropdown pills
        Text card (rounded border, bottom-center "Text"):
            _font_pair: A− and A+ rounded pills (last-pressed highlighted with crisp ring)
            Format labeled rounded dropdown pill
        Actions card (rounded border, bottom-center "Actions"):
            word ABOVE each glowing colored beacon lamp (real tk.Button):
            green Add -> ftb_action_add
            yellow Save -> ftb_action_save
            red Delete -> ftb_action_remove

    # ── Universal, context-dispatched actions (identical in every panel) ──
    ftb_action_add:    try each panel's add-from-toolbar; else click an
                       "add/new/create/upload" button in the active context
    ftb_action_save:   journal? save entry. notes? save. else click the active
                       panel/dialog's "Save" button; else fire Ctrl+S
    ftb_action_remove: try each panel's remove-from-toolbar; else click a
                       "delete/remove/clear" button; ALWAYS confirm first
```

**Design laws carried here:** every clickable control remains a real
`tk.Button` or `tk.OptionMenu` (ART-IS-NEVER-A-CONTROL); rounded borders
and beacon icons use per-root cached Pillow art with pure-Tk fallbacks;
color == meaning (green go / yellow save / red stop-delete); picker
captions sit above values while `StringVar` values stay pure; at 1097 px
the five groups land on 2 rows (`Dictate, Read, Voice` / `Text, Actions`),
and at 760 px whole groups wrap cleanly into 3 rows (`Dictate, Read` /
`Voice` / `Text, Actions`) without clipping. Text-size + Format presets
touch the READING panes only, never the navigation lists.

## 11. The paste-to-section workflow (traffic light × entry windows)

Intake (the owner's QA workflow, proven out 2026-07-25): copy in the
Library → paste into a little entry window → green ➕ (or yellow 💾) →
the entry lands in Topics / Glossary / Commentary. This pseudocode is
the FOURTH source of truth for that workflow — the other three are the
three synced copies of the code (GitHub, the live install, the OneDrive
clone). If they ever disagree, rebuild to this.

```text
ON green ➕ Add:
    IF an entry window is open (hook _ftb_inline_input registered):
        COMMIT it (run the hook); STOP.
    FOR each panel handler (prompt library, library, planner, matrix,
                            journal, review):
        IF that panel's WINDOW EXISTS and it claims the click: STOP.
    IF the Study workspace WINDOW EXISTS (not just a remembered tab):
        SWITCH on the visible tab:
            topics     -> open the new-topic box
            glossary   -> open the Glossary entry window
            commentary -> open the Commentary entry window
        STOP.
    ELSE fall through: breadcrumb to qa_debug.log + status-line hint.

ON yellow 💾 Save:
    IF an entry window is open: COMMIT it (same hook); STOP.
    ... existing panel chain unchanged ...

ENTRY-WINDOW LIFECYCLE (Glossary / Commentary / new-topic box):
    ON OPEN:  register save() as _ftb_inline_input — a CONTRACT the
              toolbar honors first; never a heuristic button search.
    ON CLOSE: clear the hook ONLY if it is still ours (identity check —
              a newer window may have taken the slot).
    LAYOUT:   button row packs BOTTOM-FIRST (Tk starves the last-packed
              widget, so bottom-first means Save can never clip);
              NO grab_set (a grab freezes the toolbar).

KNOWN TRAP (worked out here before code):
    _study_active_tab OUTLIVES the Study workspace window — it is a
    memory, not a state. On window close _study_win is nulled but the
    tab key persists. ANY dispatch keyed on the tab MUST also verify
    _study_win exists, or it acts on a ghost. (The legacy save/remove
    handlers survive only by accident — dead-widget TclError makes them
    decline. New routes must check the window explicitly.)
```

## 12. The Front Door — guided session flow (proprietor's design, 2026-07-26)

**2026-12-10 design amendment.** The owner designated the City Gates as a
ratings and snapshot screen. The July design below records the earlier flow.
Each colored gate names a rating slider. Session setup opens first and
leads the navigation, followed by Wheel of Life,
Goals, Track, and Study. Begin Session is the primary action beside the timer.

**Opening and check-in refinement.** The purpose stays still and wraps beside
Edit. The selected embedded page is visibly marked. Session timestamps govern
when the handoff is available. The Wheel's save row follows the ratings and
target, followed by the saved score and history. This refinement uses the
existing session and snapshot records.

### Session and Wheel rules

```text
OPEN Session setup with the handoff and session fields
SHOW the purpose text at rest with Edit beside it
WHEN Edit is pressed
    OPEN a box that wraps the sentence
    OFFER Cut, Copy, Paste, Select all, and Clear on right-click
    ON OK, save the sentence and say Purpose saved
WHEN Daily lead measures is open
    OFFER that same mouse menu on each line
    An empty line still retires that measure on Save
THE toolbar reads with Piper Amy and Piper Ryan when those files are installed
    The installer fetches both. The files are not stored in git
MARK the selected embedded page
SHOW End session when the saved start has no matching finish
    A legacy finish older than the start belongs to the previous session
IN a separate Session Start window, put the task and notes before the handoff
    and scroll the form above the fixed timer and action row
WHEN Session setup is selected
    SHOW the existing form and keep the timer state
    SHOW Today's task from opening_task of the saved primary task
    SHOW the leftover line from leftover_line of the open planner
        tasks and count_do_items of the Do Now body
    An empty task says "Name one task for this sitting."
    Both leftover counts at zero leave that line empty
    session_briefing stays in the kernel. This panel does not call it.
    The wheel gate looks for those three calls inside the builder
WHEN Begin Session is pressed
    WRITE the new start, task, and notes using atomic file replacement
    IF saved, show End session, open Do Now, and start the chosen duration
    IF saving fails, show the error in setup
WHEN End session is pressed
    OPEN the handoff for the current session
WHEN Save handoff is pressed
    RELOAD the session record and verify that the same start is still open
    MERGE the wrap-up and next task into the record and save atomically
    IF saved, show confirmation and hide End session
    IF saving fails, keep the form open and show the error
WHEN Wheel of Life is selected
    SHOW City Gates with the ratings and mark Wheel of Life selected
FOR each life area
    SHOW its name and color as a static label beside its rating slider
WHEN a rating changes
    REFRESH the summary of lowest-rated areas
WHEN Save snapshot is pressed
    STORE the current ratings in a dated snapshot
    IF saved, show the date beside Save snapshot and refresh the score and trend below
    IF saving fails, show the error and keep the ratings in view
WHEN Goals is selected from another page
    SHOW the Goals panel that belongs to this Session Start view
    OPEN its blank worksheet with goals from every area
WHEN Goals is selected while already open
    KEEP the current worksheet and its draft
```

Accept when setup opens first, opening setup leaves the timer idle, Begin
Session starts the selected duration, and the Wheel and Goals remain reachable.
All eight ratings must still round-trip through a saved snapshot.

Universal-design guided flow: ONE entry, one job per screen, data walks
forward, no re-entry. Anchored in W3C COGA guidance (one purpose per
screen, minimal distraction, consistent cues, chunked steps, low memory
load), Hick–Hyman, and the curb-cut principle: built for neurodivergent
users, costs neurotypical users nothing.

```text
THE FLOW (the proprietor's spec, verbatim in structure):

  FRONT DOOR = ☸ Wheel of Life, wearing its OWN distinct color.
      No Start/Goals/Matrix tabs in view — the rooms remain,
      reached only by walking the flow (escape hatch: rooms stay
      programmatically reachable; guided path is the DEFAULT).

  THE KEY: before anything else, set today's 1-10 on the areas.
  THEN: push ONE colored area button →

  GOALS (one worksheet, area badge in the same color):
      write the goal (~3 sentences: what + why-now) → Save →
      AUTO-ADVANCE to →

  MATRIX (Eisenhower): sort THE GOAL's work:
      do-now / defer / delegate / schedule →

  PLAN (day planner): the do-now and scheduled items LAND here as
      tasks — carried, never re-typed → the goal's next step is
      the day's "idea" (this is what I'm working on: my mental
      stability / my finances / …) →

  START: click ▶ Start and begin the session with the plan loaded.

CARRY RULES (no re-entry):
  area color+icon+name ride the whole flow (redundant coding);
  goal title seeds the matrix entry; matrix do-now/schedule seed
  planner tasks (the Goals "Add to calendar" tie already exists —
  reuse, don't duplicate).

PHASES (each shippable alone, one commit each):
  A: wheel = default + only visible tab, distinct color band;
     Save goal auto-advances to Matrix           [small-functional]
  B: goal → matrix carry ................ EXECUTED 2026-07-27
     (lyceum/flow_carry.next_action: first plan line, else title →
      Do-Now bullet via add_text_to_matrix_quadrant, sourced 🎯)
  C: matrix → planner carry ............. EXECUTED 2026-07-27
     (the same next action lands on TODAY's planner via the house
      calendar idiom '🎯 goal: step', deduped case/space-insensitively
      so a re-save never doubles the day; kernel rules in
      lyceum/flow_carry.py)
  D: ▶ Start session + loaded-plan summary ... EXECUTED 2026-07-27
     (session_briefing + count_do_items kernels; the Start room
      rebuilds the briefing every time it is shown — today's tasks
      ✔/▫ capped at 6, Do-Now count, empty plan speaks)

MATRIX DECLINE (2026-12-10) — new-goal Save only, after the row commits:

  the goals INSERT has already kept state["id"]
  TRY add_text_to_matrix_quadrant
  IF it returns false OR raises:
      do not read the planner day          // today and _subst were
      do not write a planner row            // only assigned on success
      TELL both facts: goal #id is saved, and the Matrix carry did not land
  ELSE:
      resolve the planner day and write the planner row as before
      TELL the existing carried / already-there / planner-miss sentence

KNOWN TRAP: hiding tabs must NOT orphan the rooms — every room
  reachable through the flow, verified per phase; a room you can't
  reach is a regression, not a simplification.
```

### §12 amendment (2026-07-26, F4): doors and the cost carry rule

The house has THREE doors, all on the Session tab bar: ☸ Wheel (front,
blue) · 📊 Track (garage, indigo) · 📓 Study (back, red). Planning and
Money are NOT doors: planning is the flow's destination, and money is
a CARRY — a cost attribute captured while walking the flow (a goal's
medication refill has a price and a pharmacy trip: the price belongs
to the budget, the trip to the schedule/do-now). Until the cost carry
is built (Phase B/C), the Planning hub and Money panel keep interior
doors at the Start room's foot — the trap rule holds: no orphan rooms.

### §12 amendment (2026-07-26, F6): the color law

Paint is code. (1) The traffic light's meanings are RESERVED — green
go/add, yellow save, RED stop/delete only (platform HIGs; ISO 3864
gives red the strongest reserved meaning): no room or door identity is
ever red-family. (2) Identities never duplicate the traffic light's own
shades. (3) No hue family repeats within one view — humans discriminate
only ~6-8 color categories in context (Ware). Applied: Study door
red→teal, Track door indigo→slate (ended the blue-family duplicate with
the front door), Career area red→brown. Gated: contrast, door
distinctness, and a computed red-family reserve check.

## 13. The Hero's Journey layer (proprietor's design intake, 2026-07-26)

Narrative theming over the EXISTING structure — never new mechanics.
The frame: no one is coming to save you; the dashboard is the
companion; the Sentinel challenges at the wall (§ F7); the Wheel's
seven colored buttons ARE the seven gates of the city; Reward-Draw is
the loot (variable-ratio, honesty-gated); streaks and trend graphs are
the character sheet.

```text
LAWS OF THE LAYER (ADHD-safe gamification):
  1. Theme = COPY + COLOR only. No new screens, popups, animations,
     or mechanics in the name of fun — for this audience the story
     must never become the distraction (W3C COGA: minimal
     distraction; the owner's own guardrail).
  2. Honesty survives the theme: reward payloads stay source-cited;
     no manufactured praise; numbers stay numbers (SUS, streaks).
  3. Attribution survives the theme: Hill/Tracy/Ziglar concepts keep
     their credits in code comments; the UI wears the game voice.
  4. Chore quests (money week: paycheck → rent → utilities) may be
     REFRAMED as quest steps in copy, but the figures are never
     softened — the game makes the truth pleasant, not vague.

PHASED (each = copy-level, one commit):
  G1: Wheel = the Seven Gates (header + focus line)      [ready]
  G2: Goals worksheet = the Quest (title copy)            [next]
  G3: Matrix = the War Room; Planner = the March          [later]
  G4: Money chore-flow quest copy (per Law 4)             [later]
```

### §13 amendment (2026-07-26, G5a): the wall is real, the law is realer

Logged decision (proprietor's enthusiastic order): the City Gates panel
carries STATIC vector art — a stone wall, crenellations, central arch
with portcullis, the Sentinel standing watch — drawn in ~30 lines of
canvas primitives, responsive to width, no images, no dependencies.
Two laws bound it: §13 Law 1 (static, muted — scenery never spectacle)
and the new ART-IS-NEVER-A-CONTROL law, earned from this shop's own
A−/A+ canvas-button defect: decoration and interaction never share a
widget; everything clickable stays a real tk.Button. Gated in tests.

### §13 amendment (2026-07-26, G5b + G4a): the fuller castle + the Treasury

Logged decisions. G5b: the wall doubled down — flanking towers with
arrow slits, wooden gate behind the portcullis, subtle top-light on
the stone; still static, muted, never a control. G4a: the Money panel
is **💰 The Treasury** (window, header, interior door). The G4 quest
vocabulary, per the proprietor: the empire being grown is YOUR OWN
financial security and five-year plan; the invaders are creditors and
grocery runs — "keeping the wolves at bay," not fighting armies; a
bank errand is a supply run to town. Candidate hero vocabulary: "What
are your labors today?" (the proprietor's Theseus framing — and the
black-sail story is the canonical CHECKLIST-FAILURE parable: one
forgotten step, catastrophic cost; the shop's gates exist so finances
never fly a black sail). Law 4 stands over all of it: figures are
never softened — the game makes the truth pleasant, not vague.
(Money Hub / Time-vs-Money renames wait for G4 proper.)

### §13 amendment (2026-07-26): the Idea Collision wheel + the gate's biggest catch

Logged decision from the proprietor's polymathy research intake. The
clinical-science-gate REJECTED the intake document's fabricated
evidence (an unverifiable 2026 journal, hyper-precise effect sizes,
an implausible fMRI-plus-cortisol school study) — the fabrications
are named in the whitepaper notes as a teaching specimen. What
SURVIVED and shipped: Llull's Ars Magna combinatorial wheel as a pure
kernel (lyceum/idea_collision.py) behind the ⚡ Collide button on the
Glossary tab — draws two of the user's OWN studied concepts (glossary
terms + topic titles) and prompts the connection. Honest evidence
label: retrieval practice (strong support) + elaboration (moderate,
Dunlosky et al. 2013); NO neuro-training claims, ever. Also
recognized: the document's "Phase 5" (spaced repetition) has been in
production here since the SRS sprint — FSRS, append-only review log.
Rejected as scope creep: graph-database re-platform, neurodivergent
diagnostic profiling, TEKS compliance mapping (wrong product).

## 14. The cognitive-flow attachment point (parked design, 2026-07-27)

Intake from the proprietor's agentic-patterns research, gated. The
payload that survived: the app's information-processing spine is now
DOCUMENTED in the README (input → process → data → decide → external
knowledge → knowledge/output — the classic systems model), and future
agentic loops attach HERE, not ad hoc.

```text
PARKED KERNEL (ships only WITH its first consumer, per the dead-code
law — a doorway to nowhere is a defect, not a placeholder):

  lyceum/cognitive_flow.py
      FlowState: inputs · process_results · data_snapshot · decision ·
                 external_knowledge · knowledge · output
      pure nodes: process(state, fn) → decide(state, router) →
                  knowledge(state, writer)
      runner:    run_minimal_cycle(...) — headless, deterministic,
                 tested with temp_study_db like every kernel

ADMISSION CRITERIA (all three, in order):
  1. a scoped consumer exists (scope-first: in/out/acceptance/lifecycle)
  2. kernel + tests land green BEFORE any UI wiring (classroom-code)
  3. any behavioral claims pass clinical-science-gate; framing stays
     free of neuromyths (the intake document's left-brain/right-brain
     costume is a documented myth and was rejected on arrival — the
     payload was judged separately, which is the whole method)

Candidate first consumers: the §12 Phase B-D data carries; a
"morning briefing" loop over the grounding feed; the Vault Catalog.

### §13 amendment (2026-07-27): the Forged Draw + the light-board triage

The 'dendritic polymath / OmniCore' intake was triaged on a light
board: RED — knowledge-graph lattice (the same re-platform rejected
twice, renamed) and the undefined "audio-spatial map" (🔊 Read already
serves); YELLOW-parked — cluster-based SRS (the honest core is
INTERLEAVING, which has real evidence, but it needs the rejected graph
and would modify a validated FSRS scheduler that isn't broken);
GREEN, corrected and SHIPPED — the Forged Draw: completing an ⚡ Idea
Collision is a REAL completion, so its popup carries a one-shot
"⚒ Forged it — claim the draw" button wired to the existing
honesty-gated Reward engine (event 'idea-collision-forged'). No new
visuals (§13 Law 1); one claim per collision. Real science under the
intake's costume, named honestly in the glossary: spreading
activation (Collins & Loftus 1975) and structure-mapping (Gentner
1983) — the invented vocabulary (dendritic polymath, OmniCore,
quantum cognition, DSO-AIR) rejected as technobabble.

### §14 amendment (2026-07-27): the assistant reads associatively

The proprietor asked the right version of the question: not "should
the HUMAN learn dendritically" but "can the app's resident mind
ACQUIRE information associatively — as a tool, without harm?" Answer:
yes, and it shipped — one associative hop in the grounding retrieval
(lyceum/local_context.py): pseudo-relevance feedback (Rocchio;
Manning-Raghavan-Schütze IIR ch.9), the retrieval analogue of
spreading activation. First pass ranks; the best passages are mined
for RECURRING novel terms; every document is re-scored with original
terms at double weight plus the associations — so a note that never
says "quokka" is still reached through "marsupial." Pure kernel,
deterministic, literal mode preserved (associative=False), zero new
dependencies, assistant stays stateless. The gated verdict: this was
the honest core of three rejected graph-lattice pitches, delivered in
~40 lines on the existing kernel.

### §14 amendment (2026-07-27, second): the concept-map presentation

The proprietor articulated the discipline's own principle unprompted:
"we can't change the mind of the app — but we can PRESENT information
to it the way a didactic polymath would receive it." That is context
engineering: the model is fixed and used exactly as its engineers
designed (context in, completion out); the presentation is the
engineering surface. Shipped: the grounding string is now a CONCEPT
MAP — ■ ANCHOR (direct matches) first, then ◆ NEIGHBORS (reached only
through the associative hop) with the linking concepts NAMED in the
header — so the mind receives the user's knowledge as anchor + labeled
branches instead of an undifferentiated pile. The mind untouched, the
table set differently. Gated: presentation-order and link-naming
tests; the suite's own doc-limit bracket contract caught and corrected
a header regression before it shipped.
