# Shop Punch List — the running ledger

Standing document, ordered by the proprietor 2026-07-25. Construction
vocabulary on purpose: a **punch list** is the trade's running record of
every item still open on a job, walked at each visit until every line is
struck. This one adds the classroom's discipline on top: every defect is
**classified**, classes are **tallied**, and a class that keeps recurring
gets a **🔴 red plum** — a standing order to stop patching instances and
trace the class to its origin. (The practice is textbook: defect
classification per IEEE 1044 plus trend analysis; the Former-Bugs page
is the *history*, this page is the *watch list*.)

**Foreman's duties on this page:** read it at every session start; add a
tally mark whenever a fix lands; strike lines when the owner's UAT
confirms; escalate any class reaching 3 marks to 🔴 and open a
trace-to-origin investigation as its own ticket.

---

## A. Defect-class tally (the red-plum board)

| Class | What it looks like | Marks | Status |
|---|---|---|---|
| Invisible state | control works but shows nothing (checkbox, meter, status — and now ART: drawn ≠ visible) | 10 (2026-07-27: the invisible skyline, values 1.17:1) | 🔴 red plum — standing design law: every action shows visible proof |
| Precondition quietly false | "button does nothing" because selection/focus/window silently invalid | 4 (2026-07-25: stolen selection, hidden confirm, ghost tab, empty curselection decline) | 🔴 red plum — decline paths must LOG (breadcrumb) and TELL (status line), never just return |
| Cross-cutting affordance missed | app-wide feature (clipboard menu, mic enrollment) skips one widget | 3 (glossary dialog, commentary dialog, earlier mic boxes) | 🔴 red plum — hand-applied sweeps always miss one; every sweep now ends with a static gate |
| Clipped/unreachable controls | Short windows or High-DPI scaling clip controls or prevent scrolling to content | **14 recorded occurrences**: three early rows, the Wheel (#22 and GATE-12), five separately affected Study panels (GATE-13), the compact Session End form, the floating-toolbar Speed dropdown (`Q35`, 2026-12-19), two Windows 175% High-DPI toolbar layout defects (`Q47` stale `_FlowFrame` settle and `Q48` hardcoded `308×38` Focus card, 2026-12-20), and AI Chat's `32 pt OpenDyslexic` High-DPI collapse (`Q55`, 2026-12-21: default `width=80` + `height=4` input box shoved `Send` off-screen and crushed `chat_history` to `0 px`) | 🔴 Trace the layout mechanism across affected views; standing laws: measure from live font metrics, always set `width=1` on expanding `tk.Text` widgets and pack right-hand buttons FIRST, and test real High-DPI + `32 pt OpenDyslexic`. See [Batch 8 intake](#december-20-2026--batch-8-high-dpi-toolbar--focus-fixes-q47q48) and [scroll-contract tests](../../tests/test_scrollfit.py). |
| Heuristic where a contract belongs | search/guess dispatch missing in the field | 2 (find-a-save-button ×2 widenings) | ⚠ watch — rule: a second miss converts the heuristic to a registration |
| Stale lifetime (memory outlives owner) | `_study_active_tab` outliving its window; Reader sash `after()` outliving destroyed `PanedWindow` | 2 (`_study_active_tab`, Reader sash callback `d91afcb` → fixed on `antigravity/reader-sash-lifecycle`, full suite & Windows QA pending) | ⚠ watch — Blueprint §11 and [Reader sash lifecycle](Rebuild-Blueprint.md#reader-sash-lifecycle) document |
| Save confirmation before persistence is verified | The UI reports a saved value after an unverified update or a failed file write | **2 verified paths**, Bill Sentinel and Session End | ⚠ Check failure, readback, and retry from the actual action. See [Former Bugs](Former-Bugs-and-Regressions.md#2026-12-10--save-confirmation-must-follow-persistence). |
| Paperwork drifted from reality | a record states a path, slug, count or claim the repo no longer matches — and the next worker follows the record | **5** (one December 10 recheck and four found 2026-11-17: the live-install path in two wiki pages · the pre-rename repo slug in `Development-Workflow.md` §1 · `SDLC_STATUS.md` current-state claims of 8 then 34 tests, 953 functions, 23.6k LOC · the `Session-Notes-and-Handoff.md` at-a-glance block at v0.9 / 34 tests / HEAD `aea48c8`) | 🔴 **RED PLUM — class enacted and escalated 2026-11-17 by the board's own mechanical rule (3 marks = 🔴), not by foreman fiat.** Trace-to-origin already visible: current-state facts are written in prose in many places with no single source of truth and no gate, so each page rots independently and the next worker trusts whichever one he opens. Named design law: **a document that states a current fact must be checkable, or it states history and says so.** Static gate owed: a headless test asserting (a) the live-install path and repo slug named in the wiki resolve to this checkout and this remote, and (b) any test count quoted in docs matches the suite's real size. Gate is NOT yet written — it is the one piece of code this close-out leaves owed |

**Rule:** 3 marks = 🔴. A 🔴 class gets a named design law, a static gate
where possible, and its next occurrence is treated as a process failure,
not a code failure — the question becomes "why did the law not hold?"

## B. Open punch items (walk at every session)

**Eisenhower triage 2026-07-25** (working order in
`docs/foreman/TOPICS.md`): DO → #3 (executed). SCHEDULE → cycles: #5,
then #4, then #9-implementation (blocked on delegate), then v1.0 cut
(proprietor's word). DELEGATE → #8, #9-scope-call (Falcon One).
DEFER → #6, #7 (scope-first before any code).

**Eisenhower triage 2026-07-30** (proprietor's order: DO-now queue
cleared, promote the deferred/scheduled items in order of date and
importance): **DO, foreman** → 'reader' ghost-tab defect (green-lit,
executed same session), then #5 silent-declines sweep (oldest open
engineering item, red-plum law, first motion next session). **DO,
Falcon One** → #11 signs UAT + 'reader'-fix UAT; Recycle Bin click
(C: at ~4 GB free); then #10 SUS scorecard (oldest open owner item,
2026-07-26). **SCHEDULE** → #4 legacy-handler sweep (rides behind #5,
same seam family); `.aitk` 20 GB relocation to E: (awaits owner OK);
hub-window signage extension (scope call). **DELEGATE** → Q3
warehouse freight to E: after the owner's pruning pass (foreman);
Imprint archive-ledger paperwork (concept, scoped when called).
**DEFER** → #6 Vault Catalog, #7 script-export, imaging node,
CleanroomIntake benchmark (owner's want, optional). **DELETE** →
nothing; the archive law stands.


**Eisenhower triage 2026-08-03 (proprietor's clear-the-board order:
everything green-lighted, nothing parked, Pomodoro execution):**
**DO NOW, foreman, one cycle each** → C1 ✅ warranty pair executed this
session (A−/A+ ceiling now SPEAKS “at MAXIMUM”; Treasury hub gained
wheel-scroll + wide slider so the 🔍 Zero-Based Audit door is reachable
— root cause: below-the-fold + no wheel binding; PLUS third live-DB
test-isolation leak fixed with temp_study_db in RetrieveContextRecursionTest).
C2 → hub-window signage. C3 → CleanroomIntake retrieval benchmark.
C4–C7 → scope statements, one per cycle, in order: #13 analytics panel,
#12 Prompt Fragment Vault, #6 Vault Catalog, #7 script-export; each
build follows its approved scope as its own sprint. **DELEGATE, Falcon
One** → five resume blanks · Carlton ask · #10 SUS · #4 spot-check ·
UAT tonight's two fixes (wheel reaches Audit; A+ names its MAXIMUM).
**SCHEDULE** → the C4–C7 builds behind their scopes. **DO LATER (real
constraints, not deferral)** → imaging node + portable container (await
hardware/funding per the owner's own condition). **DELETE** → nothing.

**COMPLETION DECLARATION 2026-07-30 (proprietor's word, on the
record):** Sentinel Forge — Personal Development is **DONE**. The
house is built, inspected, and occupied (final walk-through
certificate: Claude AI\Portfoliooards6-07-30_FinalWalkthrough
.md — FIT FOR OCCUPANCY). The promote-the-deferred queue is
re-parked as OPTIONAL post-completion backlog — built only if the
proprietor ever orders it, owed to no one. The shop stands in
MAINTENANCE MODE: defects found in daily use get fixed under warranty;
nothing new gets built without a fresh scope. SUS scorecard remains a
measurement of the finished product, not a build item.

| # | Item | Origin | State |
|---|---|---|---|
| 1 | Owner UAT: full CRUD cycle on Topics after 68fb199 (delete topic+7 entries, add fresh, delete again) | 2026-07-25 ticket 4 | ~~STRUCK~~ — owner UAT ✅ 2026-07-25 ("read, saved, deleted, copied and pasted into every section") |
| 2 | Owner UAT: paste → ➕ Add lands entries in all three sections (b73a7cf flow) | 2026-07-25 ticket 3 | ~~STRUCK~~ — owner UAT ✅ 2026-07-25; Matrix + all three planners also UAT-passed with toolbar add/remove/mark-off |
| 3 | Read-only glossary view has no copy-out clipboard menu | 2026-07-25 audit | ~~STRUCK~~ — Eisenhower DO, executed 2026-07-25 (Copy + Select-all menu; gated) |
| 4 | Legacy save/remove handlers survive ghost-tab only via lucky TclError — sweep to explicit window checks | Blueprint §11 trap | EXECUTED 2026-07-30 — finding: NO TclError luck existed (window withdraws, widgets live); `_study_workspace_visible()` one-seam guard on all 5 tab claims + add route; 3 gates. Gates + smoke green; owner startup UAT ✅ (no error flash, clean landing). Optional 10-second spot-check remains open: workspace CLOSED → yellow Save from dashboard → expect the honest “nothing to save” line |
| 5 | Decline paths in `_ftb_action_*` chains: several return silently with neither breadcrumb nor status | red-plum class 2 | ~~STRUCK~~ — owner UAT ✅ 2026-07-30: empty journal + Save → spoken refusal on screen; notes save + spoken empty-decline verified; no silent dead-air anywhere on his walk |
| 6 | Vault Catalog (optical/external media index): archive-set export + media catalog table in study.db | owner's 2026-07-25 optical-media intake | BACKLOG — scope-first + blueprint before any code |
| 7 | Script-export pipeline for narrated educational segments (notes/glossary → script text for outside video tools) | same intake | BACKLOG — idea only, no scope yet |
| 8 | E: drive verification (E: = the 1TB external backup HDD); ~~7 unmerged branches~~ | journal 2026-07-20 | ~~STRUCK~~ — branch verdict ✅ 2026-07-26 (GitHub = main only). E: half ✅ 2026-07-30: drive mounted, NTFS healthy (931.5 GB / 718.7 free), write/read proven; Q1 storm-shelter clone landed (study.db 220 MB zero-fail, 3 repo bundles); .aitk 19.75 GB relocated via junction (zero-fail copy); folder clone pass 2 in flight |
| 10 | SUS baseline (Law 7, A-grade doctrine): proprietor takes the 10-question scorecard cold against v1.0+F-series (`docs/foreman/SUS-SCORECARD.md`), re-measures after ~2-3 weeks of daily use; target ≥85, shortfalls reported as-is | proprietor's order 2026-07-26 | OPEN — awaiting first administration |
| 9 | AI assistant grounding gaps | owner status report 2026-07-25 | ~~STRUCK~~ — scope call ✅ 2026-07-26 (proprietor: ALL FOUR sections) and implemented same session: commentaries, topic-entry bodies, Matrix, Planner added to the grounding feed (lyceum/local_context.py); headless test seeds one row per section and proves retrieval |
| 11 | Room signs: universal pictogram + word signage per panel/window (AAC picture-board principle, ISO 7001 pictograms, recognition-over-recall; extends the shipped traffic-light design language; one shared header seam) | owner's 2026-07-29 intake; board `Claude AI\Portfolio\boards\2026-07-29_RoomSigns.md` | SHIPPED (owner green light same night) — kernel `lyceum/room_signs.py` + `_draw_room_sign` seam in the study-tab loop; all 8 study rooms signed; 14 tests + static gate; smoke 8/8; suite 520 green. ~~STRUCK~~ — owner UAT ✅ 2026-07-30 ("did the walk, all eight tabs, all okay"). Hub windows (Library, Money Hub, …) NOT yet signed — extension queued in the authorized promote-the-deferred order |

| 12 | Prompt Fragment Vault: procedural-knowledge harvest from the Prompt Library (declarative→Glossary/FSRS stays as-is; procedural fragments→new additive vault table→Prompt Coach snippets). Payload admitted from a Gemini-costumed proposal per the costume-vs-payload precedent (2026-07-27); costume rejected; re-derive pseudocode before any build | owner's 2026-07-31 study session (his observation, his credit) | BACKLOG — scope-first + blueprint; shop in maintenance mode; Do Now is the job campaign |

| 13 | Progress Observatory: ONE descriptive-analytics panel answering the stakeholder question “effort, attempts, misses, supports used, consistency over time” from existing local records (aggregation only; no prediction — n-of-one overfits; admission rule ratified 2026-08-03) | owner's data-analytics coursework session | GREEN-LIT — scope-first doc = cycle C4 |

| 14 | Store-release hardening scope (`docs/SCOPE_STORE_RELEASE.md`): build repair, portability pass, privacy policy, MSIX, WACK certification, IP-clean pass (Pomodoro → "Focus Cycles"), Partner Center listing at $29.95 one-time. Carries acceptance criteria A1–A6 | foreman's 2026-08-06 sprint draft — **found unboarded on branch `forge-work` during the 2026-11-17 walk** | OPEN — **PROPOSED, awaiting Falcon One sign-off** since 2026-08-06. Three commits (`de0f49c`, `00d78fd`, `3bdfa34`) unmerged, 3 ahead / 4 behind `main`. **Pre-signature audit filed 2026-11-17** (`docs/foreman/STORE_SCOPE_PRESIGN_AUDIT_2026-11-17.md`, doc_id `SPD-FOREMAN-STOREAUDIT-001`): every claim measured against the code. Trademark exposure is **one** UI string (line 27877), not a sweep — the rest is comments, identifiers and DB schema names that `SCOPE.md`'s additive-only law says to leave alone. A3 already half-shipped by `lyceum/db/db_location.py`. Portability debt is one seam (`_onedrive_root()`) + three literals (lines 107/108/118). **None of pyinstaller / makeappx / signtool / WACK is installed** — unaccounted for in the scope. Four amendments A–D proposed; foreman recommends signing with them folded in. Triage N1 |
| 15 | Mirror-law breach, two stations: laptop `%USERPROFILE%\Desktop\Sentinel personal Development` was `main` @ `056a6f7`, clean but **109 commits behind** (files 2026-07-16, pre-v1.0); worktree `%USERPROFILE%\OneDrive\Desktop\Sentinel-Forge` was `main` @ `1177f65` with `sentinel_personal_development.py` + `sentinel.ico` **deleted** — that copy could not launch the app | 2026-11-17 board-clearing walk | ~~STRUCK~~ — owner ordered "push and sync" 2026-11-17; executed and verified. `7e8a200` pushed to GitHub (`1fc3c68..7e8a200`), both stations fast-forwarded, the two deleted files restored. **All four stations now report `7e8a200`, zero changed paths, and `sentinel_personal_development.py` byte-identical at SHA-256 `6473B149237DFFAC…` on every one** — SCOPE.md §3 satisfied by measurement, not assertion. Before destroying the one uncommitted change (`docs/PORTFOLIO_AUDIT.md` at the fourth station) its blob was compared against `origin/main`: **identical**, so nothing was lost — his own golden rule, *compare before you destroy* |
| 16 | Paperwork names the wrong live install: `Session-Notes-and-Handoff.md` and `Development-Workflow.md` both instruct editing `Desktop\Sentinel-Forge`, but the shortcut, the last run, and HEAD all say the live install is `OneDrive\Sentinel personal development`. The workflow page also still carried the pre-rename repo slug and the claim that laptop and OneDrive "are the SAME files" | 2026-11-17 board-clearing walk | ~~STRUCK~~ — foreman evidence, committed in `7e8a200`: §1 rewritten as **four stations**, the real live-install path named, the post-rename slug (`accessible-reading-study-workstation`) corrected, and the Desktop-is-not-OneDrive-Desktop trap written down in the words that caused it. History sections left as written — the archive law applies to the record, not to the instructions |
| 19 | Suite count documented but not demonstrated: README claimed 536 tests since `e764e80` (2026-08-23), never re-run | triage N8, 2026-11-17 | ~~STRUCK~~ — **run 2026-11-17: `Ran 536 tests in 97.807s` · `OK (skipped=14)`** across 53 modules. The README was exact. Stale *current-state* claims it exposed elsewhere were corrected in the same pass: `SDLC_STATUS.md` (said 8 and 34 tests, 953 functions, 23.6k LOC → now 536 tests, 1,104 functions, 28,537 lines, `BookReader` 667 methods, and the professor's 2026-06-27 verdict marked answered) and the `Session-Notes-and-Handoff.md` at-a-glance block (said v0.9 / 34 tests / HEAD `aea48c8` → now v1.0.0, 536, four synced stations; old snapshot folded away as history, not deleted) |
| 17 | OneDrive placeholder-hydration risk: files in the live install carried `RECALL_ON_DATA_ACCESS`. They hydrate on demand but a suite run, a PyInstaller build, or an offline start touches all of them at once — the exact failure that stopped the EARP suite with 25 such files | 2026-11-17 board-clearing walk | ~~STRUCK~~ — owner green-lit 2026-11-17; executed and measured. Full-tree count was **930 files, 127 unhydrated** (the earlier "180 of 198" counted only the tracked subset — corrected here rather than left standing). `attrib +p /s /d` applied: **930 of 930 now PINNED, 0 stubs.** Pinning only *queues* OneDrive's download, so hydration was then forced file-by-file rather than left to the daemon; **4 files failed on the first pass and succeeded on retry** (`CHANGELOG.md`, `tests/gui_base.py`, `tests/test_automation.py`, `tests/test_voice_pipeline.py`) — the same retry lesson the EARP shelter clone paid for. 25.5 MB on disk, C: at 33.8 GB free |
| 20 | Orphaned git worktree holding `forge-work`: a stale Claude Code worktree at `OneDrive\Desktop\.claude\worktrees\sentinel-personal-development` had the branch checked out at `3bdfa34`, which is why the branch could not be deleted. A **fifth** copy of the project nobody had counted | surfaced 2026-11-17 while executing the owner's branch-deletion order | ~~STRUCK~~ — verified redundant before anything was removed: clean tree, **0 commits not in `main`**, every file a duplicate of main's history. Branch `forge-work` deleted (was `3bdfa34`, recorded for reversal; all three of its commits — `de0f49c`, `00d78fd`, `3bdfa34` — confirmed reachable from `main`). `git worktree remove` was refused by 23 read-only files; attributes cleared on that path only, directory removed, stale `.git/worktrees/` metadata cleared, `git worktree prune` run. **One registered worktree remains, which is `main` itself.** Three other worktrees live under that folder (`imprint`, `strata`, `ecstatic-feynman-be61f1`) — other projects, deliberately untouched |
| 18 | Field observation, review Delete: 18 `ftb-review: DELETE claimed` breadcrumbs on 2026-11-17 01:13–02:48 — 2 cleared on today, 16 refused across nine past dates, five of those days re-pressed inside 1.3 s. Code inspected: `_review_remove_from_toolbar` breadcrumbs **and** speaks its refusal, so punch #5's law is honored in the letter. Open question is whether the status line registered | 2026-11-17 board-clearing walk, from his own run | OPEN — **not yet a defect.** One owner answer decides: working-as-designed, or a 🔴 invisible-state recurrence (class at 10 marks). Triage N3 |
| 23 | Goals room ignored the gate you walked through: the list query had **no `WHERE` clause** and `life_area` was **write-only** (3 statements in 28,877 lines), so every gate showed the same unfiltered list headed by the highest id — reported as *"it always shows the first goal for the mental gate"*. Second half: the purple weak-areas button was wired straight to the screen switch, handing over a stale form **still carrying the loaded goal's row id**, so the next Save was an UPDATE of an old goal — *"the gate's goal shows up in a different goal"* | owner report 2026-11-28, from his own run | **SHIPPED at `0ededcd`. November owner acceptance was partial.** Scope `docs/SCOPE_GOALS_AREA_FILTER.md` (baselined 2026-11-28), blueprint `docs/BLUEPRINT_GOALS_AREA_FILTER.md`. Filter is pure and unit-tested (`lyceum.goals.list_query`); both doors now enter through one `EnterGoalsRoom` contract; `exportselection=False` added (Law 6 item 1); the whole path breadcrumbs (it emitted **zero** before — grep of the live 43 KB `qa_debug.log` for `goal`/`area`/`gate`/`prefill` returned nothing, so **Law 1 could not be satisfied** and the diagnosis is source-measured, not log-confirmed). The old gate `test_wheel_buttons_wired_to_goals_prefill` was a **string match that never ran a line** and stayed green throughout — removed, replaced by two suites that execute the behaviour. **A7 demonstrated:** deleting the `WHERE` turns the suite red. Suite **593** green, `OK (skipped=14)`. Acceptance **A1, A2, A5, A6 are the owner's run on the real screen** — Law 6: headless probes have passed here while real clicks failed. **PRELIMINARY UAT 2026-11-28 (owner, at work): PASS so far.** His screenshot shows the Spiritual gate with `Showing: 🙏 Spiritual` under *Your goals*, the badge reading Spiritual, and the list holding only that gate's goal — **A1 and A2 evidenced.** **A5 (listbox selection not stolen) and A6 (worded empty state) were NOT exercised**, and the filter was seen on one gate, not two, so this line stays **OPEN**: preliminary is evidence, not acceptance. Full walk deferred to his next session; shipped to all four stations at `0ededcd` on his instruction ahead of it |
| 24 | Laptop station still points at the **pre-rename** remote: `%USERPROFILE%\Desktop\Sentinel personal Development` has `origin` = `sentinel-forge-personal-development`, while the live install and `Desktop\Sentinel-Forge` both carry the current `accessible-reading-study-workstation`. It fetches and pushes correctly **only because GitHub redirects a renamed repository** — a redirect the owner can remove at any time, and one that hides which repo a station is really talking to | measured 2026-11-28 while filing #23 | ~~STRUCK~~ — origin corrected and the checkout fast-forwarded on 2026-12-10. See the [recheck](#december-10-2026-rechecks). *Note: while checking this the foreman first suspected the slug in `Development-Workflow.md` §1 was stale. It is not — the doc is correct and the laptop is the odd one out. Recorded so the wrong suspicion does not get re-derived later* |
| 25 | Worksheet text boxes scroll silently with no affordance: the Obstacles field held four lines, showed the last two, and gave no scrollbar, fade or any other sign there was more above. Content is reachable, but nothing tells you it exists | paired QA walk 2026-11-29 | OPEN — **real defect, not a nit, and it has already caused harm in the shop**: the foreman read a clipped screenshot and reported two lines MISSING that the owner had in fact typed; the owner nearly retyped them. If it can mislead the two people who built it inside five minutes, a stranger has no chance. Sibling of the red-plum *clipped/unreachable controls* class and arguably nastier — unreachable content looks broken, silently-scrolled content looks complete. Recommended fix: **auto-grow** each field to its content, capped around 10 lines, then a scrollbar past the cap. The worksheet already lives in a scrolling canvas, so a taller box is free; five scrollbars on one form is clutter, and seeing the whole answer at once suits the owner's reading |
| 26 | 📅 *Add next step to calendar on* sits at the very bottom below a long worksheet, pre-fills with **today**, and nothing echoes the chosen date back until after the task is committed | paired QA walk 2026-11-29 | OPEN, low severity — **the mechanism itself is correct** (see the #21 note below). The trap is layout: a user who fills the form top-to-bottom sets the goal's *target date* up top, never reaches the bottom field, and silently gets today. The owner previously reported this as a bug; it was the trap, not the code. A mistake that happens reliably is a design fault, not a user fault. Cheap fix: echo the chosen date beside 💾 Save, or scroll the field into view |
| 27 | Deleting a goal writes **no breadcrumb**. `DELETE FROM goals WHERE id=?` is the only destructive statement against the table, it confirms first, and it leaves no trace in `qa_debug.log` | paired QA walk 2026-11-29 | OPEN — **it cost 40 minutes tonight.** The foreman measured `goals` at zero rows with 48 orphaned `goal_checkins` surviving, could not account for it, invoked the data-loss stop condition and halted the walk. The owner had simply deleted them himself before the session for a clean slate. **One log line per delete and the question answers itself in ten seconds.** Law 3's letter is satisfied (the dialog tells) but the instrument is blind to the one operation that destroys user data |
| 28 | Walking through a gate **silently discards an unsaved worksheet** — no warning, no undo | paired QA walk 2026-11-29 | OPEN — **the largest find of the walk.** The owner filled Why, Obstacles, Skills, People and a four-line plan for the Financial gate, was told by the foreman to click the Mental gate before saving, and lost all of it to one click. `_clear_form()` fires unconditionally inside `EnterGoalsRoom`. **Foreman's own contribution, stated for the record:** the gates already discarded before the 2026-11-28 one-door change; that change extended the same behaviour to the 🎯 *Set goals on weak areas* button. It was made consistent — consistently dangerous. Fix: dirty-check the form and ask *"Discard this worksheet?"* before clearing |
| 29 | Nothing restates the life area at the moment of saving. The badge sits mid-form and `Saved goal: <title>` does not name the area | paired QA walk 2026-11-29 | OPEN — demonstrated live: the rebuilt Financial worksheet was pasted while the Mental gate was open and saved as `life_area='mental'`. The app did exactly the right thing with what it was told; the owner had no cue at commit time. **Third silent default to decide something important in one session** (#26 the date, #29 the area, and the Target slider below). Fix: name the area in the save confirmation |

**EISENHOWER WALK 2026-11-17 (proprietor's order: "make sure that
everything on the board is cleared"):** every open line above now carries a
bucket in his own four — DUE NOW, DUE LATER, DEFERRED, SCHEDULED. Triage of
record, with Nexus node routing, the pseudocode call, and the three-point
mirror table: `docs/foreman/EISENHOWER_A1_2026-11-17.md` (doc_id
`SPD-FOREMAN-EISENHOWER-001`); working order mirrored into
`docs/foreman/TOPICS.md`. Lines 14–18 were added by that walk — four of the
five were invisible to this page before it. No tally marks added: no fix
landed this session, and a walk is not a fix.

| 21 | Goals worksheet: "📅 Add next step to calendar on:" accepts a date, but the planner entry lands on **today** regardless. Owner confirmed in the field twice (2026-11-18 set to 11-20 → landed 11-18; 2026-11-19 set to 11-20 → landed 11-19) | owner's daily use, 2026-11-19 | OPEN — **ROOT CAUSE LOCATED, not yet fixed.** The `_add_to_calendar` handler at `sentinel_personal_development.py:25058` is **innocent** — it reads `day_e.get()` into `dstr`, validates the format, and inserts with `dstr`. The defect is the **flow-carry path at ~:25259**, which hardcodes `today = date.today().strftime("%Y-%m-%d")` and INSERTs the goal's next step into `planner_tasks` on **today**, ignoring the date entry entirely. It fires on save / check-in — the same carry-the-data-forward mechanism that pushes the goal into the Matrix Do Now. **Candidate fix:** pass the chosen date down from the goals panel into the flow-carry call instead of letting it default to `date.today()`; fall back to today only when the field is empty. **Gate owed:** a headless test that sets the date field to a non-today value, saves, and asserts the planner row's `day` matches. Owner will take it on his next day off |

**Defect-class note for #21.** This is NOT "a control that does nothing" — it is worse: **a control that accepts the user's input and silently substitutes its own value.** The status line even reports the correct date (`Added to {dstr}`) while a second writer puts the row somewhere else, so the app tells the truth and still produces the wrong result. For an owner who uses the planner as external memory, a task filed on the wrong day is a task missed. Recommend this seeds a new tally: **"input accepted, then discarded"** — 1 mark, pending the proprietor's ratification.

| 22 | City Gates list is cut off — only gates 1–3 (Mental, Spiritual, Physical) reachable. Family, Financial, Career and Social fall below the fold with no way to scroll to them. Blocks the walk after the first gate | owner's daily use, 2026-11-19 | ~~STRUCK~~ — see the [December recheck](#december-10-2026-rechecks). **Original source diagnosis.** `sentinel_personal_development.py:13286`: `ss_frames[key] = tk.Frame(content, bg=BG_DARK)` — the Session Start panels are **plain Frames with no Canvas + Scrollbar**, so anything taller than the window is simply unreachable. On a ~1097×617 display the header art plus the gate rows exhaust the height by gate three. **The fix already exists in this codebase:** the dashboard at `:646–672` uses exactly the right scaffold — `dash_canvas` + `dash_vsb` + `yscrollcommand` + a `<Configure>` handler setting `scrollregion=bbox("all")`. Wrap the Session Start panels in that same pattern. **Gate owed:** extend the bottom-first test so it asserts every scrollable panel HAS a scroll container, not merely that the last row packed |

**Historical workarounds for #22 (November 2026).** 1) Press **A−** in the toolbar to shrink the font — more rows fit the same height. 2) Maximize or **Undock** the window. 3) **Route around the gate buttons entirely:** the purple **🎯 Set goals on weak areas** button opens the Goals panel directly, where **Life area** can be set by hand. The walk can continue on any gate using this route. *Updated 2026-11-28 (#23): that button now enters by the same contract as the gates — it clears the worksheet and shows **every area**, where a named gate shows only its own. So the route still works, but it is no longer equivalent to walking through the gate: set **Life area** by hand and expect the unfiltered list.*

## B2. Paired QA walk — 2026-11-29 (owner driving, foreman reading the log)

Method chosen by the proprietor before the walk: **go through everything,
log everything, fix nothing**, with two stop conditions — a blocker, or
anything eating real data. The data-loss condition fired once (see #27)
and the walk was stopped as agreed; it turned out to be the owner's own
housekeeping, not a defect.

**Punch #23 — the goals area filter — is one criterion from being struck.**
Measured tonight, not asserted:

| | Criterion | Result |
| --- | --- | --- |
| A1 | each gate lists only its own area | **PASS** — one goal saved, visible in exactly one gate, the other six showing their empty-state sentence |
| A2 | gate click lands on a blank worksheet with that badge | **PASS** — 18+ breadcrumbs, `badge` matches `area` every time, `form=cleared` every time |
| A3 | Save creates a goal, never edits an existing one | **PASS** — `goals` count 0 → 1, new row id=1 |
| A4 | the path breadcrumbs | **PASS** — `goals-enter:` lines throughout; it emitted nothing at all two days ago |
| A6 | worded empty state | **PASS** — `No goals behind the 💰 Financial gate yet.` seen on all seven gates |
| A7 | the gate fails when the filter is deleted | **PASS** — demonstrated 2026-11-28 |
| **A5** | listbox keeps its selection when the title field takes focus | **NOT TESTED** — needs a saved goal to select, which now exists |

**Two older items did not reproduce:**

- **#21** (calendar date accepted then discarded): typed `2026-12-01`,
  status line, planner view and the `planner_tasks` row all agree on
  `day=2026-12-01`. The handler reads the field, validates `YYYY-MM-DD`
  and rejects anything else. See #26 for what the owner actually hit.
- **#22** (City Gates unreachable below gate 3): all seven gates rendered
  and were clickable at the owner's window size. It was always a
  short-window clip, so this is a non-reproduction, not a fix.

**Observations logged, not yet boarded as items:**

- The Wheel readout paints a **decline** green — `Baseline 4.7 → now 4.3 ▼
  (target 8) — 0% of the way` in the same colour as success. The F6 colour
  law reserves red for stop/delete, so red is unavailable; green is still
  wrong. Owner's judgement call.
- Possible label collision on the roundness chart: `target 8` and
  `base 4.7` appear stacked at the right edge.
- 📸 **Save snapshot writes no breadcrumb** on success or failure. A failed
  save raises a dialog, so it speaks, but the instrument never sees it —
  the half-measure version of #27.
- The goal check-in graph's target line **does not follow the Target
  slider**: slider read 4 while the legend still read `target 10`. The
  graph redraws on resize, clear, load and check-in, but not on a slider
  change.
- Arithmetic verified by hand: the Wheel mean (7+5+7+2+2+2+5)/7 = 4.286 →
  4.3, and the lowest-gate detector correctly named all three 2s.

**Where the walk stopped.** Goal id=1 is saved under `life_area='mental'`
with an empty `target_date` and sliders at defaults. The next move is the
**edit path, which has never been tested**: load it from the Mental list,
change the badge to 💰 Financial, set the date to `2026-12-06` and the
sliders to 1 / 2 / 4, Save, and confirm it leaves Mental, follows the view
to Financial, and **updates id=1 rather than creating a second row**. A5
can be closed in the same pass.

## December 10, 2026 — LAW 12, and a gate that was lying

| Item | Found | Status |
| --- | --- | --- |
| **The CI gate reported success for a suite it never ran.** `.github/workflows/ci.yml` installed only `coverage`, never the project's test dependencies. Several test classes are guarded by `skipIf(<package> is None, ...)` -- correct for an optional APP feature, catastrophic for a GATE. On a bare runner those classes SKIP, `unittest` prints `OK`, and a green check certifies a suite that did not execute. Thirteen failing `tests/test_srs.py` tests hid behind this for an unknown number of commits. Measured both ways on 2026-12-10: bare interpreter -> `OK (skipped=14)`; interpreter with `fsrs` -> `FAILED (errors=13)`. Same command, same commit, opposite verdicts. | 2026-12-10, by an INDEPENDENT contributor (Grok, WO-002) who happened to run on an interpreter without the packages. The maintainer could not see it because he was standing on the correct interpreter -- which is exactly the wrong place from which to notice that CI has no interpreter like his. | **FIXED.** CI now installs `fsrs`, `python-docx`, `openpyxl` (only what the TESTS skip without -- the heavy runtime extras gate app features, not tests), followed by a step that imports them and asserts `srs.SRS_AVAILABLE`, failing loudly if either is false. Gate verified by reintroducing its own defect: the assertion passes on the equipped interpreter and raises `ModuleNotFoundError` on the bare one. |

**LAW 12, earned here: a gate must assert its own preconditions. A suite
that is allowed to skip what it cannot run reports success for work it
never did.** The family is familiar -- Law 11's cousin, and the fourth
member of the "guard that looks like it is working the whole time" class.
A red gate gets ignored. A GREEN gate that skips the broken tests is
worse: it actively certifies them.

**Process note, recorded against the maintainer.** WO-002 was a 110-line
order for a task with one right answer, and the maintainer put FIVE errors
in it: a false premise stated in capitals ("the two runners will not
agree" -- they agree exactly), an ambiguous search instruction, a bare
`python` command on a machine whose two-interpreter trap is a standing
note, a claim that CI was "confirmed red" when only a COMMAND had been
confirmed and not an ENVIRONMENT, and an answer key that missed three docs
already carrying the correct figure. The contributor scored 5/5 against
the rubric and beat the answer key twice. **The bottleneck in this shop on
2026-12-10 was the foreman's instructions, not the contributor's
capability.**

## December 10, 2026 — sprint intake (maintainer)

| Item | Found | Status |
| --- | --- | --- |
| **CI gate red, and has been.** `.github/workflows/ci.yml` runs on every push and pull request to `main`, so every review since the break was performed against a red build. Verified locally with CI's own command: `python -m unittest tests.test_srs` -> `FAILED (errors=13)`. Root cause traced: rename QA-19 moved the load tiers off colour words, and `lyceum/srs.py:175` kept `zone: str = "GREEN"` as its default argument, which the new validator rejects. One defect, thirteen symptoms. | 2026-12-10 maintainer intake, during branch-protection setup | **WORK ORDER 001 ISSUED** - see [WO-001](../work-orders/WO-001-srs-zone-default.md). Class: incomplete cross-cutting rename, already the board's red plum. A permanently red gate is the same family as Law 11 - a guard that looks like it is working the whole time. |
| **Fresh-database schema still carries the old tier vocabulary.** `lyceum/db/study_db.py:800-801` creates `grid_cards` / `memory_cards` with `DEFAULT 'GREEN'` and `CHECK (zone IN ('GREEN','YELLOW','RED'))`. The QA-19 migration at lines 1285+ detects `'GREEN'` in the stored CREATE and rebuilds the table, so a brand-new database is created wrong and then immediately repaired. Self-healing, therefore latent - but every fresh database pays a table rebuild on first init, and the repair is the only thing standing between a new install and the old vocabulary. | 2026-12-10, found while scoping WO-001 | OPEN - **deliberately NOT bundled into WO-001.** Mixing a latent schema fix into the gate-unblocking change would double the review surface and make the contributor decide two things. Own work order when the gate is green. |

## December 10, 2026 rechecks

| Record | Current evidence |
| --- | --- |
| **#22 / GATE-12** | The earlier entries record the same clipped Wheel. [GATE-12 and GATE-13](../QA_SWEEP_2026-12-04_GATES.md#gate-12--city-gates--the-lower-gates-are-clipped-and-nothing-scrolls) record the dashboard repair and five other Study panels affected by height pinning. Windows QA against `7f18de0` reached the Wheel save row on the dashboard and in the compact standalone window. Count the Wheel once. |
| **Compact Session End form** | The next-task and save area could extend below the form. Windows QA against `7f18de0` reached the fixed Save handoff control and verified failure and retry. This is a separate clipping occurrence. |
| **#24 / laptop checkout** | Resolved during housekeeping. The local Desktop checkout was clean at `26e0bd3`, 82 commits behind `7f18de0`. Its origin was corrected to the canonical GitHub URL and it fast-forwarded. |
| **Paperwork drift** | The current README still described a scrolling banner and gave the old clone URL. The Wiki landing page and handoff contained obsolete release or test summaries. The [engineering index](Engineering-Index.md) and [current verification](Testing-and-QA.md#current-verification) now link the maintained evidence. |

## December 19, 2026 — Batch 4 QA intake (next batch)

*Captured during live owner QA of Batch 3 (`4f413a0`) on `Study Notes` with all four offline Piper voices. Full shift handoff lives in [docs/foreman/FOREMAN_LOG_2026-12-19.md](../foreman/FOREMAN_LOG_2026-12-19.md).*

| ID | Class | Symptom & verified root cause | Priority | Status |
| --- | --- | --- | --- | --- |
| **Q34** | TTS boundary sanitization | **Piper "running water" returns on raw Markdown links & spaceless URLs/UUIDs.** Live owner UAT on `Ryan (US Male)` (both `Entire text / Slower` and `Sentence / Normal`) spoke normal English prose cleanly, then garbled specifically on `[qa_walk_2026-12-18.md](file:///.../718c1302-a824-412c-9b12-6ac5af2ad811/qa_walk_2026-12-18.md)`. Verified via `normalize_for_speech()`: raw `[label](url)` and spaceless `file:///` / `https://` URLs with hex UUIDs pass straight through, forcing `espeak-ng` to phonemize 100+ unbroken symbols/digits into one VITS call. **Fix:** In `lyceum/text_norm.py`, convert Markdown links `[label](url)` → readable `label` (preserving on-screen text untouched) and replace bare `https?://...` / `file:///...` URLs and long UUID hashes with short spoken labels (`"web link"` / `"file link"` / `"id"`). Guarded by `tests/test_text_norm.py` and `tests/test_qa_batch4_2026_12_19.py`. | High | **FIXED (Batch 4, `0795571`) — awaiting owner UAT** |
| **Q35** | Clipped/unreachable controls (🔴 red plum) | **Floating-toolbar Speed dropdown clips the last letter (`🐇 Faste▾`, `🐢 Slowe▾`).** Captured in owner's live screenshots on `Faster` and `Slower`: the wide rabbit/turtle emoji takes ~2.5 character cells on Windows `Segoe UI`, pushing the final character of `🐇 Faster` / `🐢 Slower` / `🐢 Slowest` under the chevron. **Fix:** Added emoji-aware `widest_display()` in `lyceum/labels.py` and sized the `Speed` picker pill from it in `_build_floating_toolbar_widgets`, guarded by a real-Tk pixel width gate in `tests/test_qa_batch4_2026_12_19.py` + `tests/test_toolbar_groups.py`. | Medium | ~~STRUCK~~ — **owner UAT ✅ 2026-12-19** (live screenshots confirm `🐢 Slower` & `🐇 Faster` unclipped) |
| **Q36** | Performance / UX polish | **Word-by-word (`Scope: Word`) feels sluggish on long blocks.** Spawning a fresh `piper.exe` process for every single word adds ~0.65 s model-load overhead between words. **Fix / option:** Keep a persistent Piper stdin/stdout worker for `Word` mode or document short-script guidance (`Entire text` / `Sentence` for long text). | Low | **BACKLOG — Parked (`4D`)** |

## December 19, 2026 — Batch 5 QA intake & fixes (`Q37`–`Q40`)

*Full Priority-Table diagnostic in [FOREMAN_LOG_2026-12-19.md](../foreman/FOREMAN_LOG_2026-12-19.md#2-priority-table-diagnostic-q37--why-only-en_us-ryan-medium-failed) and permanent proofs/pseudocode in [Sentinel-Fix-Log.md](Sentinel-Fix-Log.md).*

| ID | Class | Symptom & verified root cause | Priority | Status |
| --- | --- | --- | --- | --- |
| **Q37** | TTS voice model defect & code-span sanitization | **Only `en_US-ryan-medium` collapsed to `3.88–5.16 w/s` ("running water") on clean prose** while `Amy`, `Cori`, and `Alan` passed; backtick emojis (`🐢 Slowest`, `🐇 Faster`) also leaked into `espeak-ng`. **Fix:** Upgraded `MALE_VOICE` to `en_US-ryan-high` (`2.06–2.82 w/s`), added `en_US-joe-medium` (`2.09–2.68 w/s`), retired `en_US-ryan-medium` via `RETIRED_VOICES` in `lyceum/tts_voices.py` + `scripts/install_tts.ps1`, and stripped `_NON_SPEECH_SYMBOLS` in `_normalize_code_span()`. | High (`🎯 1A` + `🗓️ 2B`) | ~~STRUCK~~ — **owner UAT ✅ 2026-12-19** (all 5 voices passed 3-pass QA!) |
| **Q38** | Control alignment & clipped-row prevention (🔴 red plum) | **`End session` sat misaligned beneath `Minimize` on Study, Main Dashboard lacked `Minimize`, and `_FlowFrame.finalize()` shrank height without updating `_last_h` (clipping wrapped Row 2).** **Fix:** Pinned matched `[⏹ End]` + `[— Minimize]` side-by-side top-right on BOTH bars and synced `self._last_h = total_h` inside `_FlowFrame.finalize()`. Guarded by `tests/test_qa_batch5_2026_12_19.py`. | High | ~~STRUCK~~ — **owner UAT ✅ 2026-12-19** (`b6e2e76`) |
| **Q39** | Navigation flow & muscle memory | **Study bar order mixed Companion, Study tools, Library, and Review.** **Fix:** Locked left 7 dark Study tabs (`🤖 AI Chat` through `🗂 Card Grid`) and ordered colored pop-out tools to `📂 Open → 📚 Library → 🧠 Review → 🗒 Prompts` (Choice A, Batch 6). | Medium | ~~STRUCK~~ — **owner UAT ✅ 2026-12-19** (`b6e2e76`) |
| **Q40** | Cross-window bookend symmetry | **Main Dashboard duplicated `🤖 Chat` and `⏹ End session` at the bottom of `Check-In` instead of matching Study's top bar.** **Fix:** Anchored `🤖 AI Chat` at slot #1 left of `Check-In` on Main's top bar (`[⏹ End] [— Minimize]` on the right) and removed the redundant inline bottom row. | Medium | **FIXED (Batch 5, `8ecd431`) — awaiting owner UAT** |
| **Q41** | Single-row fit & badge reflow | **Live `🧠 Review (12)` due badge widened Study bar ~10 px past `1087 px` maximized laptop width, leaving a ~68 px gap before `⏹ End` and dropping `🗒 Prompts` alone onto Row 2.** **Fix (Choice A, Nano Banana blueprint `e682c95`):** Reordered 4 colored tools to `📂 Open → 📚 Library → 🧠 Review → 🗒 Prompts` (`padx=3`), sized matched `⏹ End` / `— Minimize` to `width=9` (`75×30 px` on both bars), and added `btn.master.reflow()` in `_srs_update_review_badge()`. Guarded by real-Tk `1087 px` single-row proof in `tests/test_qa_batch5_2026_12_19.py`. | High | ~~STRUCK~~ — **owner UAT ✅ 2026-12-19** (`b6e2e76`, live screenshot 1-row green) |
| **Q42** | TTS boundary sanitization | **Commas between backtick code spans were stripped by per-segment leading-comma regex, gluing filenames into 120-char blobs, and `75×30` passed raw `×`.** **Fix:** Run line-leading comma strip once after rejoining segments and expand `_DIM_CROSS` (`×` → `by`) in `lyceum/text_norm.py`. Guarded by `tests/test_text_norm.py` + `tests/test_qa_batch7_2026_12_19.py`. | Medium | **FIXED (Batch 7) — awaiting owner UAT** |
| **Q43** | Cross-cutting affordance missed (🔴 red plum) | **`_study_add_from_toolbar()` omitted `study_notes` and left an orphan grey `＋ New` button on Study Notes header.** **Fix:** Wired **🟢 Add** directly to Study Notes (auto-saving unsaved edits first, then opening a fresh date-stamped note) and removed the leftover grey `＋ New` button. Guarded by `tests/test_qa_batch7_2026_12_19.py`. | High | **FIXED (Batch 7) — awaiting owner UAT** |
| **Q44** | Clipped/crowded control polish | **`OpenDyslexic` sat snug against the Format dropdown arrow at hardcoded width `11`.** **Fix:** Sized Format pill via `max(13, widest_display(presets) + 1)`. Guarded by `tests/test_qa_batch7_2026_12_19.py`. | Low | **FIXED (Batch 7) — awaiting owner UAT** |
| **Q45** | Floating toolbar layout ergonomics | **`❓ Tour` and `⇱ Undock` consumed ~115 px in an upper-right rail while Row 2 was half empty.** **Fix:** Moved `Tour` and `Undock` side-by-side into a matching rounded `Toolbar` card right behind `Actions` on Row 2. Guarded by `tests/test_toolbar_groups.py` + `tests/test_qa_batch7_2026_12_19.py`. | Medium | **FIXED (Batch 7) — awaiting owner UAT** |
| **Q46** | ADHD focus anchor & vertical space | **`🎯 Active sitting` lived only on an extra strip beneath Study tabs.** **Fix:** Added a matching steady `10 pt` bold `Focus` card right behind `Toolbar` on Row 2 of the floating toolbar (never scaled by `A−`/`A+`, traveling across every room and undocked) and removed Study's separate banner strip. Guarded by `tests/test_qa_batch7_2026_12_19.py`. | Medium | **FIXED (Batch 7) — High-DPI clipping resolved in `Q48` (Batch 8)** |

## December 20, 2026 — Batch 8 High-DPI Toolbar & Focus Fixes (`Q47`–`Q48`)

*Caught by owner live UAT of Batch 7 on 175%-scaled Windows High-DPI (`1920 × 1080`). Permanent ≤4-sentence proofs and pseudocode live in [Sentinel-Fix-Log.md](Sentinel-Fix-Log.md); shift handoff in [FOREMAN_LOG_2026-12-20.md](../foreman/FOREMAN_LOG_2026-12-20.md).*

| ID | Class | Symptom & verified root cause | Priority | Status |
| --- | --- | --- | --- | --- |
| **Q47** | Clipped/unreachable controls (🔴 red plum) | **Row-1 dropdown pills (`Quality`, `Scope`, `Highlight`, `Voice`) crushed to `~6 px` tall and `Highlight` sliced to `H`; undocked floating toolbar stretched to `757 px` tall at 175% DPI.** `_FlowFrame.finalize()` measured 5-layer nested `OptionMenu` pickers before idle propagation finished and `_reflow()` only re-ran on `total_h` changes, freezing stale `place(width=270, height=78)`; undocking mapped the `Toplevel` at `200 px` wide before `_ftb_size_to_contents()`. **Fix:** Flush `update_idletasks()` before measuring in `finalize()`, track `items_signature()` with bounded `after_idle` + `<Map>` settle checks, call `finalize()` synchronously when docked, and withdraw the floating `Toplevel` until sized (`1452 × 233`). Guarded by 100%-DPI + 175%-DPI real-Tk gates in `tests/test_toolbar_groups.py`. | High | ~~STRUCK~~ — **owner UAT ✅ 2026-12-20** (7/7 live screenshots green across all Study rooms) |
| **Q48** | Clipped/unreachable controls (🔴 red plum) | **Row-2 `Focus` card chopped Line 1 and sliced Line 2 horizontally in half at 175% High-DPI.** Batch 7 hardcoded `width=308, height=38` with `pack_propagate(False)`, while `Segoe UI 10 bold` requires `31 px/line` (`62 px` for 2 lines) under `enable_high_dpi_awareness()`. **Fix:** Replaced fixed pixels with live font-metric sizing via `focus_box_geometry(linespace, char_width, lines=2, chars_per_line=43)` (`602 × 70 px` at 175% DPI, `344 × 42 px` at 100% DPI) and pixel-aware 2-line wrapping via `fit_focus_lines()`. Guarded by `tests/test_toolbar_layout.py` + 175%-DPI real-Tk gate in `tests/test_toolbar_groups.py` and live High-DPI `PrintWindow` captures. | High | ~~STRUCK~~ — **owner UAT ✅ 2026-12-20** (7/7 live screenshots green across all Study rooms) |
| **Q49** | Cross-window navigation symmetry & dead chrome | **Library window put its action bar upside-down at the bottom, left an empty `lib_tools` strip at the top, scrambled Study tab order (`AI Chat` buried, `Journal` stranded, `Card Grid` missing), mixed button heights without `_FlowFrame` wrap, and omitted the top-right `— Minimize` bookend.** **Fix:** Shared `STUDY_DARK_TABS` + `LIBRARY_TOOLS` in `lyceum/session_front.py`, moved all 7 dark Study tabs + Library tools + matched `— Minimize` into one `_FlowFrame` top bar in `open_library()`, removed dead `lib_tools` and bottom bar, and added live reflow in `_ambience_sync_button()`. Blueprint `335a8f1` + Nano Banana diagram (`library-bar-unified-2026-12-20.jpg`). | Medium | ~~STRUCK~~ — **owner UAT ✅ 2026-12-20** (refined by `Q50` below) |
| **Q50** | Control redundancy / Traffic-Light consistency | **`📂 Open` on Study and `➕ Add files…` on Library duplicated the floating toolbar's universal `🟢 Add` lamp.** **Fix:** Retired `📂 Open` from Study (`10` clean buttons) and `➕ Add files…` from Library (`9` clean buttons), leaving the floating toolbar traffic light (`🟢 Add` · `🟡 Save` · `🔴 Delete`) as the single go-to add/save/delete control everywhere (plus Explorer drag-and-drop), and wired `_library_search_entry` focus + `_ftb_last_focus_target` on open and re-lift for immediate first-click routing. Blueprint `9c19947` + Nano Banana diagram (`traffic-light-only-bars-2026-12-20.jpg`). | High | ~~STRUCK~~ — **owner UAT ✅ 2026-12-20** (live screenshots of Study & Library green) |
| **Q51** | Cross-window bookend symmetry | **Library top bar carried `[— Minimize]` alone without `[⏹ End]` beside it, unlike Main Dashboard and Study Workspace.** **Fix:** Added shared `SESSION_END_BUTTON_ATTRS` in `lyceum/session_front.py`, wired matched `_library_session_end_btn` directly left of `_library_min_btn` in `open_library()`, and synced all 3 windows in lockstep inside `_refresh_session_end_button()`. Blueprint `d65e6da` + Nano Banana diagram (`library-end-bookend-2026-12-20.jpg`); guarded by 3-window pixel-parity test in `tests/test_qa_batch9_library_bar_2026_12_20.py` (`1,425` passing, `0` skipped) and live High-DPI capture. | Medium | ~~STRUCK~~ — **owner UAT ✅ 2026-12-20** (8/8 live screenshots green across Library & Study) |
| **Q52** | Control redundancy / Traffic-Light consistency | **Prompt Library carried three legacy bottom buttons (`➕ Add`, `+ New`, `📋 Paste → Response`) fighting the docked Floating Toolbar Traffic Light, while `🟡 Save` refused brand-new entries.** **Fix (Option A):** Added pure decision kernel (`missing_prompt_fields`, `classify_prompt_add`, `classify_prompt_save`) in `lyceum/prompt_archive.py`, removed all three legacy bottom buttons and dead paste helper in `open_prompt_library()`, wired `🟢 Add` (auto-save + fresh blank prompt, safe draft guard), `🟡 Save` (insert new & update existing), and `🔴 Delete` (safe archive) to match Study Notes & Journal, kept right-click Paste + `Ctrl+V`, and wired focus + `_ftb_last_focus_target` on open/re-lift. Blueprint `9d1019d` + Nano Banana diagram (`prompt-library-traffic-light-2026-12-20.jpg`); guarded by `tests/test_prompt_archive.py` + `tests/test_qa_batch12_prompt_library_traffic_light_2026_12_20.py` (`1,432` passing, `0` skipped) and live High-DPI capture. | High | **FIXED (Batch 12) — awaiting owner UAT** |
| **Q53** | Invisible state, cross-cutting affordance missed, & jargon UX (🔴 red plum) | **`Memory Review` used unexplained Anki jargon (`1 Again / 2 Hard / 3 Good / 4 Easy`), had no Floating Toolbar docking (`▶ Read`, `A−/A+`, `🔴 Delete`), gave zero way to retire unwanted cards (leaving deleted Glossary terms stuck forever), and wiped its own comeback feedback immediately inside `_next_card()`.** **Fix (Option A):** Added pure formatting, non-mutating FSRS `preview_rating_intervals()`, `retire_by_source()`, and `retire_missing_sources()` in `lyceum/srs.py`; docked the Floating Toolbar to `"srs_review"`, switched card display to scrollable read-only `tk.Text` enrolled in `_apply_study_legibility()` + `_mic_target`, replaced Anki labels with plain-English companion timers (`1 Still learning` / `2 Tough` / `3 Got it!` / `4 Know it cold`) + live comeback preview + 1-line helper, fixed `_next_card(clear_feedback=False)` so feedback stays visible, wired `🔴 Delete` to confirm & safely retire (`suspended=1`), and synced Glossary deletions immediately. Blueprint `9b9f3fa` + Nano Banana diagram (`memory-review-companion-2026-12-20.jpg`); guarded by `tests/test_srs.py` + `tests/test_qa_batch13_memory_review_companion_2026_12_20.py` (`1,440` passing, `0` skipped) and live High-DPI capture. | High | ~~STRUCK~~ — **owner UAT ✅ 2026-12-21** (owner confirmed labels, timing, and Glossary retirement clear & working) |
| **Q54** | Context-window overflow, cross-cutting affordance missed, & small-model UX mismatch | **AI Chat silently flooded `llama3.2:3b`'s `2048`-token window with up to 6 unbounded background buckets (causing Ollama truncation & drift), sent 0 prior turns (total amnesia on follow-ups), pushed cloud-model `Prompt Coach` clutter, lacked `A−/A+` / `OpenDyslexic` enrollment, and auto-read replies unexpectedly.** **Fix (Path 1):** Added `lyceum/chat_specialist.py` (`assemble_local_turn`, `trim_to_token_budget`, `apply_quick_job`, `budget_meter_state`) and backwards-compatible multi-turn `history` support in `ai_brain.py`; rebuilt `_build_tab_ai_chat()` with one explicit `Look in:` picker (`Just my message`, `My Card Grid`, `My Library`, `Attached file`), 4 Small-Model Quick Jobs (`Tidy text`, `Key points`, `Title note`, `Find card`), a live word-budget meter that refuses oversized messages before sending while keeping the draft intact, 2-turn memory reset on `Clear Chat`, opt-in `🔊 Auto-Read` (default off), and live `A−/A+` & `Format` legibility enrollment. Blueprint `3a8bb22` + schematic (`ai-chat-local-specialist-2026-12-21.jpg`); guarded by `tests/test_chat_specialist.py` + `tests/test_qa_batch14_ai_chat_local_specialist_2026_12_21.py` (`1,451` passing, `0` skipped) and live High-DPI capture. | High | ~~STRUCK~~ — **owner UAT ✅ 2026-12-21** (confirmed clean with `Q55` live screenshot; merged to `main` @ `dc9fc5d`) |
| **Q55** | Clipped/unreachable controls (🔴 red plum) | **On 175% High-DPI + zoomed `OpenDyslexic`, AI Chat's `height=4, width=80` input box ballooned past 300 px (crushing Chat History to `0 px` and slicing `Quick jobs` in half), shoved cyan `Send` off the right edge, and repeated a duplicate `AI Chat` header below Study's room sign.** **Fix:** Added `input_legibility_spec()` (`max 16 pt`, `spacing=2`, preserving `OpenDyslexic` family) in `lyceum/chat_specialist.py`; rebuilt AI Chat on a 5-row `grid` (`row 1: weight=1, minsize=140`, slim Row-0 utility strip, `width=1, height=4` history, `width=1, height=2` + scrollbar composer) and packed `btn_send` FIRST on the right. Blueprint `7479a8d` + Nano Banana diagram (`ai-chat-hidpi-layout-2026-12-21.jpg`); guarded by `32 pt OpenDyslexic` real-Tk gate (`1,452` passing, `0` skipped) + live 175% DPI `OpenDyslexic 28 pt` capture (`HIST_H=297 px`, `SEND_W=104 px`, `QUICK_OK=True`). | High | ~~STRUCK~~ — **owner UAT ✅ 2026-12-21** (owner verified live screenshot clean; merged to `main` @ `dc9fc5d`) |

## December 23, 2026 — Batch 16 Campus CS/HCI UX, Universal Follow-Me Toolbar & Clean IP Scrub (`Q56`–`Q77`)

*Full scope, pseudocode, and Nano Banana blueprint in [QA-BATCH-2026-12-23-batch16-campus-ux-follow-me-toolbar.md](../work-orders/QA-BATCH-2026-12-23-batch16-campus-ux-follow-me-toolbar.md); permanent ≤4-sentence proof in [Sentinel-Fix-Log.md](Sentinel-Fix-Log.md); shift handoff in [FOREMAN_LOG_2026-12-23.md](../foreman/FOREMAN_LOG_2026-12-23.md).*

| ID | Class | Symptom & verified root cause | Priority | Status |
| --- | --- | --- | --- | --- |
| **Q56–Q58** | Layout clarity, contrast & clean IP | **Check-In & City Gates wording/font polish:** `_ask_text` ignored `OpenDyslexic`, Purpose prompt lacked North Star clarity, Scoreboard used 4DX `"Daily lead measures"`, City Gates collided `target`/`base` labels & froze wraplengths. **Fix:** Reading font in `_ask_text`, North Star prompt + plain-English `Daily actions`, subtle `#334155` input borders, separated City Gates `base`/`target` labels, `"City Gates over time"`, responsive wraplengths, and clean tied `(at N/10)` wording. | High | **FIXED (Batch 16) — awaiting owner UAT** |
| **Q59, Q62, Q66** | Heuristic where a contract belongs & focus hijack | **Secondary rooms lacked Follow-Me toolbar docking, background Study Notes hijacked Traffic Light `🟢 Add` clicks from Goals/Plan, and closing a room left blank toolbar slabs or Windows root focus bounce.** **Fix:** Added pure `lyceum/room_dock.py` + explicit `_register_dockable_room()` across all dockable Dashboard, Study, Library, Prompt, Review, Plan, and Track windows (skipping `Focus Block` & `Vision` slideshow), collapsed vacated hosts (`pack_forget()`), guarded `<FocusIn>` against transient root bounces, and gated Study Traffic Light hooks on `_study_owns_toolbar()`. | High | **FIXED (Batch 16) — awaiting owner UAT** |
| **Q60–Q61, Q63** | Cross-cutting affordance missed & pinned navigation | **Main Dashboard scrolled its 8-tab bar off-screen, Goals lacked right-click Paste on date boxes, duplicated inline `+New`/`Save`/`Delete`, and lacked an `All areas` toggle or Gate icons.** **Fix:** Pinned Dashboard header + 8-tab bar above `dash_canvas` with dynamic subtitle sync; wired Goals pure Traffic Light (`_goals_hooks`), clipboard menus on `target_e`/`day_e`, clickable `All areas` toggle, and Gate icon + crisp solid dot `●` rows. | High | **FIXED (Batch 16) — awaiting owner UAT** |
| **Q64–Q69, Q71–Q76** | Clipped/unreachable controls (🔴 red plum), safe delete & atomic SQLite | **All 13 Plan drawers carried redundant CRUD buttons, frozen pixel widths, missing `<MouseWheel>` scrollbars, orphaned delete handlers, non-atomic Weekly Roles saves, `-topmost` Vision slideshow locks, and fuzzy badge emojis.** **Fix:** Unified all 13 Plan drawers (`Priority Table` Option A, `Weekly Schedule`, `Idea Vault`, `Focus Block` Choice A 3-tier fallback, `Your Compass`, `Daily 10 Goals` with `☐` archive check-offs, `Step Checklists` Choice A, `Weekly Roles` atomic `_db_transaction()` + header week nav, `Habits` side-by-side compact builder + double-prefix guard, `Reverse Map` Choice A, `Vision Board` honest copy + safe `vision_board/` asset copy + non-`-topmost` player, `Job Ready` solid dot + responsive cards) onto ~1040 px Follow-Me layouts with `<MouseWheel>`, clipboard menus, and confirmation-gated Traffic Light Delete. | High | **FIXED (Batch 16) — awaiting owner UAT** |
| **Q70** | Permanent engineering standard | **Owner ordered permanent alignment with modern college CS/HCI textbooks, Microsoft Fluent 2 / Windows App Guidelines, WCAG 2.2 AA, atomic SQLite, and Store clean-IP rules.** **Fix:** Created `.claude/skills/modern-hci-ux/SKILL.md` and registered it in `AGENTS.md`. | High | **SHIPPED (Batch 16)** |
| **Q77** | Store compliance, clean IP & dashboard clarity | **Track Hub carried legacy 4DX / password-tool cards, pie-chart clutter without undo, mismatched titles, and Settings/Reward defaults retained third-party trademark strings (`Pomodoro`, Jocko Willink, Brian Tracy).** **Fix:** Trimmed `open_track_hub` to 4 Store-safe pillars (`⏱ Time Log` sorted horizontal bars + recent-entry undo, `🪞 Evening Check-In`, `📅 Daily Streaks`, `🚫 Focus Boundaries` with Store-safe note); scrubbed `Pomodoro` and living-author reward defaults to public-domain & original Sentinel lines. | High | **FIXED (Batch 16) — awaiting owner UAT** |
| **B17 (Queued)** | Business Finance 101 consolidation | **`💰 Treasury` 6-pillar consolidation (Option A locked in):** consolidate overlapping money/finance drawers into 6 textbook personal-finance pillars while preserving 100% of existing SQLite user rows intact. | Medium | **QUEUED — Batch 17 (next after Batch 16 UAT)** |
| **B18 (Queued)** | Digital-Library CS upgrades | **`📚 Library` upgrades:** Windows `vista` ttk Treeview dark-slate headers, persistent Resume Last Page / `% Read` bookmarks, and SQLite FTS5 full-text book search. | Medium | **QUEUED — Batch 18 (after Batch 17)** |

## December 24, 2026 — Batch 17 intake, and a Batch 16 escape

Foreman's law audit filed as `docs/foreman/BATCH17_INTAKE_AUDIT_2026-12-24.md`
(doc_id `SPD-FOREMAN-B17INTAKE-001`), measured at `fc0c305`.

| # | Item | Origin | State |
|---|---|---|---|
| 30 | **`modern-hci-ux` §2.5 escape: two 4DX strings survived the Batch 16 IP sweep.** `sentinel_personal_development.py:13285` ships `"You can't manage the RESULT (a lag measure)…"` and `:13431` ships `"No lead measures yet…"`. Batch 16 scrubbed *lead/lag measures* from `lyceum/first_screen.py` and shipped; the main file was missed. **No static gate was built,** though the standing law for this class requires one | foreman's law audit 2026-12-24, measured against the §2.5 skill Antigravity merged at `4ad598d` | OPEN — **warranty work on Batch 16, not Batch 17 scope.** Adds a mark to the 🔴 *cross-cutting affordance missed* class, which is the class whose own law reads *hand-applied sweeps always miss one; every sweep now ends with a static gate.* The sweep shipped without the gate and the law predicted the result exactly. **Owed:** a static gate failing the build when any §2.5 banned term appears in a `.title()`, a `text=` label, a `messagebox` argument, or a `Door()` display name. A fourth mark on this class takes it to a process-failure review |
| 31 | **Treasury consolidation has a primary-key hazard.** `treasury_doors.door` is a `TEXT PRIMARY KEY` holding door keys; collapsing 17 doors into 6 pillars orphans every key that does not survive, while Option A promises 100% of rows preserved. Twenty more §2.5 violations sit on the Treasury surface | same audit | OPEN — **intake, not yet scoped.** Antigravity writes the normative pseudocode per the [design loop](Assistant-Collaboration.md#0-the-design-loop-authorized-2026-12-24). Foreman's recommendation on the record: separate key from display name, so the IP scrub and the consolidation become one edit with no migration |

**Tally note.** No marks added for a fix — no fix landed this session, and a
walk is not a fix. Line 30 is a *recurrence of a red-plum class* and the
proprietor rules on whether it takes the class to 4.

---

## C. How a line moves

OPEN → owner UAT / foreman evidence → STRUCK (moved to Former-Bugs or
CHANGELOG with its lesson) — or → BACKLOG (wanted, not scoped) — or
→ 🔴 investigation (recurrence traced to origin; outcome is a design
law + gate). Nothing is deleted from this page; struck lines move to
the history pages. The ledger is the memory; the red plums are the
alarm.
