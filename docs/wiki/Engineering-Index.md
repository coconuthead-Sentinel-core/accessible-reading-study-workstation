# Engineering Change and Defect Index

Start here when designing a change, checking a fix, or seeing a symptom again.
The owner's standing check-in rule is the [Sentinel game rule](Sentinel-Game-Rule.md).
The first-screen walk of 2026-12-11 is [Batch 2026-12-11](../work-orders/BATCH-2026-12-11-first-screen.md). Identification only. Code waits for the owner.
The toolbar walk of 2026-12-15 is [Batch 2026-12-15](../work-orders/BATCH-2026-12-15-toolbar.md). The owner authorized the code the same morning. B28 and B29: the purpose box wraps and has a right-click Cut, Copy, Paste, Select all, and Clear. B30: each Daily lead measures line has that menu, and an empty line still retires the measure on Save. B27: the installer fetches Piper Amy and Piper Ryan. Ryan is the male file named in the 2026-12-04 note. The files are not downloaded by this change. B31 is the already-merged B22 behavior and was not recoded. On December 15, about 9:30 AM America/Chicago, the owner required pull request 56 to wait until `test_wheel_navigation_color_and_goal_carry` matched Session setup. That gate now looks for `opening_task`, `leftover_line`, and `count_do_items`. Both CI checks passed (Python 3.13 at 9:46 AM and 3.11 at 9:50 AM America/Chicago); PR #56 was merged into `main` as `8383d515612d6c76ffb91fa6c523ba90ab7bbb17` at 9:54 AM. Owner screen check pending.

The pre-code toolbar-group design for 2026-12-16 is recorded in the
[work order and pseudocode](../work-orders/TOOLBAR-GROUPS-2026-12-16.md),
with its [accepted schematic](../work-orders/toolbar-groups-2026-12-16.jpg).
That five-group design is the historical baseline. The owner later
authorized the toolbar sprint; the current seven-group behavior, including
the `Toolbar` and `Focus` cards, is recorded in
[Rebuild Blueprint §10](Rebuild-Blueprint.md#10-the-floating-toolbar-control-cluster-the-safe-spot)
and measured by [test_toolbar_groups.py](../../tests/test_toolbar_groups.py).
The 2026-12-16 branch's five-group variant is retained in Git history but
does not replace the newer seven-group implementation.

The first-screen QA batch and unified room-flow work order for 2026-12-18 is
recorded in [QA-BATCH-2026-12-18-first-screen.md](../work-orders/QA-BATCH-2026-12-18-first-screen.md)
(branch `antigravity/qa-first-screen-batch-2026-12-18`, covering defects `Q1`–`Q23`,
Option B Real Archive viewer, Session End 3-box form, unified left-to-right room bar,
Matrix/Planner in Planning, and optional visible Focus Timer on Matrix).

The Round 2 QA batch work order for 2026-12-18 is recorded in
[QA-BATCH-2026-12-18-batch2.md](../work-orders/QA-BATCH-2026-12-18-batch2.md)
(branch `antigravity/qa-batch2-rooms-voices-2026-12-18`, covering `Q24`–`Q31`:
Piper `v1.0.0` voice pin + stderr/SAPI fallback, high-contrast City Gates slider
thumbs, approved 7-tab Sentinel naming & brand scrub, unified `_pulse_button`,
standalone Plan-owned Priority Table & Weekly Schedule windows with no duplicate
`Begin Session` or Study tabs, unified responsive Plan/Treasury/Track hub cards,
and Check-In-only Purpose/Scoreboard layout).

The Round 3 QA batch work order for 2026-12-18 is recorded in
[QA-BATCH-2026-12-18-batch3-voices.md](../work-orders/QA-BATCH-2026-12-18-batch3-voices.md)
(branch `antigravity/qa-batch3-voices-speech-2026-12-18`, covering `Q32`–`Q33`:
speech-only Markdown/emoji cleaner, Piper-safe `piper_utterances()` sentence
chunker preventing VITS "running water" duration collapse, and curated 4-voice
`v1.0.0` US+UK offline Piper pack with friendly Voice picker labels).

For the latest shift handoff, permanent pseudocode fix log, **Batch 5**
(`Q37`–`Q40`), **Batch 6** (`Q41` Choice A with Nano Banana visual blueprint),
**Batch 7** (`Q42`–`Q46`: backtick-comma speech fix, Study Notes 🟢 Add,
airy `Format` pill, Row-2 `Toolbar` & traveling `Focus` cards), **Batch 8**
(`Q47`–`Q48`: High-DPI `_FlowFrame` child-settle fix, compact undock height,
and extended DPI-scaled `Focus` card — Owner UAT ✅ 2026-12-20), and
**Batch 9** (`Q49`: Unified Library Top Bar matching Study Workspace with
Nano Banana visual blueprint `335a8f1`), **Batch 10** (`Q50`: Pure
Traffic-Light book management removing `📂 Open` and `➕ Add files…` with
Nano Banana schematic `9c19947` — Owner UAT ✅ 2026-12-20), and **Batch 11**
(`Q51`: Complete 3-window symmetry adding matched `[⏹ End]` beside
`[— Minimize]` in Library with Nano Banana schematic `d65e6da` — Owner UAT ✅
2026-12-20), and **Batch 12** (`Q52` Option A: Prompt Library pure Traffic Light
retiring all three legacy bottom buttons and aligning `🟢 Add` / `🟡 Save` /
`🔴 Delete` with Study Notes & Journal, Nano Banana schematic `9d1019d`), and
**Batch 13** (`Q53` Option A: Companion Memory Review with docked Floating
Toolbar for `▶ Read` / `A−/A+` / `🔴 Delete` card retirement, plain-English
timed rating buttons, persistent feedback banner, and Glossary deletion sync,
Nano Banana schematic `9b9f3fa` — Owner UAT ✅ 2026-12-21), and **Batch 14** (`Q54` Path 1: AI Chat Calm Local Specialist with strict total word budget,
single-focus `Look in:` picker, 2-turn memory, 4 Small-Model Quick Jobs, live
`A−/A+` & `Format` legibility, and opt-in `🔊 Auto-Read`, blueprint `3a8bb22` — **Owner UAT ✅ 2026-12-21**),
**Batch 15** (`Q55`: AI Chat 5-row grid High-DPI & `OpenDyslexic` layout
repair guaranteeing roomy `32 pt` Chat History, unclipped `Quick jobs`, compact
2-line composer, and right-locked `Send`, Nano Banana schematic `7479a8d` — **Owner UAT ✅ 2026-12-21**),
and **Batch 16** (`Q56`–`Q77`: permanent `.claude/skills/modern-hci-ux/SKILL.md`,
pure `lyceum/room_dock.py`, Universal Follow-Me Floating Toolbar & Study anti-hijack,
pinned Dashboard tabs, all 13 responsive Plan drawers, Track's 4 Store-safe pillars
with sorted horizontal Time Log bars, and clean-IP scrub, Nano Banana blueprint `84843e2`),
start at the
[Sentinel Running Fix Log](Sentinel-Fix-Log.md) (governed by
[.claude/skills/sentinel-fix-log/SKILL.md](../../.claude/skills/sentinel-fix-log/SKILL.md)),
[Modern Campus CS/HCI & Fluent 2 Skill](../../.claude/skills/modern-hci-ux/SKILL.md),
[Stage 1 Optional BYOK Gemini API Client Work Order (2026-12-31)](../work-orders/WO-2026-12-31-gemini-api-client.md),
[Option A Multi-Entry Keys & Vault (Windows Credential Manager) Work Order (2027-01-01)](../work-orders/WO-2027-01-01-keys-vault-credman.md),
[Shop Foreman Handoff Log (2026-12-23)](../foreman/FOREMAN_LOG_2026-12-23.md),
[Batch 16 Work Order & Nano Banana Diagram](../work-orders/QA-BATCH-2026-12-23-batch16-campus-ux-follow-me-toolbar.md),
[Shop Foreman Handoff Log (2026-12-20)](../foreman/FOREMAN_LOG_2026-12-20.md),
[Batch 15 Work Order & Nano Banana Diagram](../work-orders/QA-BATCH-2026-12-21-batch15-ai-chat-hidpi-layout.md),
[Batch 14 Work Order & Blueprint Schematic](../work-orders/QA-BATCH-2026-12-21-batch14-ai-chat-local-specialist.md),
[Batch 13 Work Order & Nano Banana Diagram](../work-orders/QA-BATCH-2026-12-20-batch13-memory-review-companion.md),
[Batch 12 Work Order & Nano Banana Diagram](../work-orders/QA-BATCH-2026-12-20-batch12-prompt-library-traffic-light.md),
[Batch 11 Work Order & Nano Banana Diagram](../work-orders/QA-BATCH-2026-12-20-batch11-library-end-bookend.md),
[Batch 10 Work Order & Nano Banana Diagram](../work-orders/QA-BATCH-2026-12-20-batch10-traffic-light-only.md),
[Batch 9 Blueprint & Nano Banana Diagram](../work-orders/QA-BATCH-2026-12-20-batch9-library-bar.md),
[Batch 8 Work Order](../work-orders/QA-BATCH-2026-12-20-batch8-dpi-toolbar-focus.md),
[Batch 7 Work Order](../work-orders/QA-BATCH-2026-12-19-batch7.md),
[Batch 6 Work Order & Nano Banana Diagram](../work-orders/QA-BATCH-2026-12-19-batch6-study-bar.md),
[Batch 5 Work Order](../work-orders/QA-BATCH-2026-12-19-batch5.md),
[Shop Punch List](Shop-Punch-List.md#december-20-2026--batch-8-high-dpi-toolbar--focus-fixes-q47q48),
and [Former Bugs & Regressions](Former-Bugs-and-Regressions.md#2026-12-18--2026-12-19--session-breadcrumb-trail-toolbar-rooms--piper-voices).

The [Sentinel Change Record skill](../../.claude/skills/sentinel-change-record/SKILL.md)
describes how to update the records. The [repository workflow](Development-Workflow.md#1-the-four-stations-and-the-golden-rule)
identifies all four stations.

## Owner decision and active work — 2026-12-15

The owner's decision, recorded Tuesday, December 15, 2026, at about
8:25 AM America/Chicago, is that **Sentinel Personal Development is the
only active project**. Strata Console (both the browser page and local
console) is set aside: do not code it or file its defects here. The local
console will not be picked up again until the owner adds memory to the
laptop.

At the 8:25 AM check, GitHub `main` was
[`4a64d408`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/commit/4a64d408771d6423f43eecfeacd27d1b7ae3adc3).
[#56](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/pull/56)
was open from `cursor/toolbar-voice-batch-note-182f`, later updated to
`80e95e19a0a65a3dc0cda2bf26343346559ad994`. It wraps the purpose box,
adds its mouse menu and one on each lead-measure line, and names Piper
Amy and Ryan in the installer. The voice model files are not in Git.

At about 9:30 AM America/Chicago, the owner decided PR #56 must wait
until the Start-room test matches Session setup. Commit
[`b006bfd`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/commit/b006bfd0a64ed9f7238ecb2c7b60955525277055)
updates the test. The Python 3.13 check passed at 9:46 AM and the
Python 3.11 check passed at 9:50 AM America/Chicago. PR #56 was merged
at 9:54 AM America/Chicago as
[`8383d51`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/commit/8383d515612d6c76ffb91fa6c523ba90ab7bbb17).

After the merge, pull the live install, run `scripts/install_tts.ps1`,
restart, and check the purpose box, lead-measure mouse menu, and voice
menu. These post-merge owner-requested verification steps remain
pending.

Preserve `antigravity/reader-sash-lifecycle` at
`9110a1afd5a866972199bdedfbfa34d3663f60ba` and
`codex/grok-build-goal-carry-feedback` at
`eed9af59ca41e8030a14deb29a41a717a11ff48d`; do not delete either branch.

## Current baseline

- The tagged release is [v1.0.0](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/tree/v1.0.0).
  [GitHub main](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/tree/main)
  carries the subsequent development and fixes.
- On December 11, 2026, the Windows run against
  [`9821c05`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/commit/9821c05)
  reported **`ran 1293 | failures 0 | errors 0 | skipped 0`** through
  `scripts/ci_test_gate.py`, gate exit **0**. See
  [Testing and QA](Testing-and-QA.md#current-verification). *The earlier
  entry here claimed 1,224 tests at `7f18de0`, a commit that predates
  WO-001; corrected 2026-12-11 under WO-010 W-10.*

## Verified changes

| Change | Source commit | Design and verification |
| --- | --- | --- |
| The Start-room gate follows today's task. The session panel is unchanged. | [`b006bfd`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/commit/b006bfd0a64ed9f7238ecb2c7b60955525277055) | [Session and Wheel rules](Rebuild-Blueprint.md#session-and-wheel-rules). `tests/test_wheel_area_buttons.py`: `Ran 12 tests` OK, including `test_wheel_navigation_color_and_goal_carry`. Removing every `opening_task` call makes that gate fail. `tests/test_flow_carry.py` and `tests/test_session_front.py`: `Ran 32 tests` OK. CI passed on Python 3.11 and 3.13 on PR #56. Owner screen check pending. PR #56 merged as [`8383d51`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/commit/8383d515612d6c76ffb91fa6c523ba90ab7bbb17). |
| The purpose box wraps and takes a mouse menu. Each lead-measure line takes that menu. The installer fetches Piper Amy and Piper Ryan. | [`7306d8a`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/commit/7306d8a) | [Front door](Rebuild-Blueprint.md#session-and-wheel-rules). `tests/test_tts_voices.py` and `tests/test_clipboard_wiring.py`: `Ran 19 tests` OK. The voice files were not downloaded. Owner screen check pending. |
| A declined Matrix carry no longer reports that the new goal failed to save | [`04c4feb`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/commit/04c4feb) | [Matrix decline](Rebuild-Blueprint.md#12-the-front-door--guided-session-flow-proprietors-design-2026-07-26). `tests/test_goal_matrix_decline.py` drives the real Save button on `temp_study_db()` with isolated sidecars. Before the fix: 1 failure, dialog `Could not save goal` / `cannot access local variable 'today' where it is not associated with a value`. After the fix: `Ran 2 tests in 44.914s` OK. The success case still writes the Matrix body and one planner row. Owner screen check pending. |
| City Gates became static rating labels | [`0ecb8d8`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/commit/0ecb8d8) | [Session and Wheel rules](Rebuild-Blueprint.md#session-and-wheel-rules). [Gate widget check](../../tests/test_wheel_area_buttons.py) verifies labels are static. |
| Goals moved into Session Start navigation | [`13a2c25`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/commit/13a2c25) | [Session and Wheel rules](Rebuild-Blueprint.md#session-and-wheel-rules). [Goals navigation checks](../../tests/test_goals_one_door.py) cover tab order, worksheet entry, and ratings-only Wheel behavior. |
| Session setup opens before the timer starts | [`e747734`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/commit/e747734) | [Session and Wheel rules](Rebuild-Blueprint.md#session-and-wheel-rules). Automated navigation and timer checks plus a Windows walkthrough verified setup, selected duration, and the task and notes passed to Do Now. |
| Bill Sentinel shows one selected bill and verifies payment readback | [`7877a45`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/commit/7877a45) | [Bill review rules](Rebuild-Blueprint.md#bill-sentinel-review). [Bill tests](../../tests/test_bills.py) cover dates and classification. Windows QA used a temporary bill to check cancel, write failure, missing readback, payment, and reopening. |
| Purpose banner, active page, session handoff, and snapshot placement | [`7f18de0`](https://github.com/coconuthead-Sentinel-core/accessible-reading-study-workstation/commit/7f18de0) | [Session and Wheel rules](Rebuild-Blueprint.md#session-and-wheel-rules). [Session-state checks](../../tests/test_flow_carry.py) cover open and finished sessions. Windows QA verified the main window, compact Wheel and handoff forms, dated snapshot, and handoff failure and retry. |
| Study Reader sash callback lifecycle | `antigravity/reader-sash-lifecycle` (pending merge) | [Reader sash lifecycle](Rebuild-Blueprint.md#reader-sash-lifecycle). [Reader sash lifecycle tests](../../tests/test_reader_sash_lifecycle.py) verify hidden/tiny panes, single-timer deduplication, `<Destroy>` cancellation without `bgerror`, and mapped/reopen defaults. Full suite and owner Windows QA pending. |

Use the [changelog](../../CHANGELOG.md) and Git history for earlier changes.
The [December QA pseudocode](../PSEUDOCODE_2026-12-03_QA_FIXES.md) records
reconstructed algorithms from the December 3 fixes.

## Defect lookup

The [Shop Punch List](Shop-Punch-List.md#a-defect-class-tally-the-red-plum-board)
holds confirmed recurrence counts and open items. The
[Former Bugs record](Former-Bugs-and-Regressions.md) holds verified fixes and
their lessons.

| What you see | Where to start |
| --- | --- |
| A field or button is clipped, unreachable, or only partly visible | [Clipped controls and compact session windows](Former-Bugs-and-Regressions.md#2026-12-10--compact-session-controls). See punch **#22** for the Wheel. |
| A control appears to do nothing, loses its selection, or routes to a closed window | [Former Bugs](Former-Bugs-and-Regressions.md) and the *Precondition quietly false* and *Stale lifetime* rows in the [tally](Shop-Punch-List.md#a-defect-class-tally-the-red-plum-board). |
| An action says it saved but the record or date is missing | [Bill and session save checks](Former-Bugs-and-Regressions.md#2026-12-10--save-confirmation-must-follow-persistence). |
| A local copy claims to be current, yet its hash differs | [Failed-fetch regression](Former-Bugs-and-Regressions.md#2026-11-17--already-up-to-date-from-a-station-whose-fetch-had-just-failed) and [punch #24 verification](Shop-Punch-List.md#december-10-2026-rechecks). |
| A report names a QA or GATE ID | [QA-01–25 completion report](../QA_COMPLETION_REPORT.md), [study sweep and fix log](../QA_SWEEP_2026-12.md), [December 4 Gates sweep](../QA_SWEEP_2026-12-04_GATES.md), and [December 5 Gates sweep](../QA_SWEEP_2026-12-05_GATES.md). |
