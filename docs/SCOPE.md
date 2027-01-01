# Scope Statement — Sentinel Forge, Personal Development

> Written retroactively per the `scope-first` skill (§4): the scope below is
> reconstructed from the shipped truth of the repository and baselined on the
> owner's sign-off. From this point, work is checked against it; changes to
> it are explicit logged decisions (one line in `Assistant-Notes.md` §5),
> never drift. Standards frame: ISO/IEC/IEEE 12207 · SWEBOK · IEEE 29148.

_Baselined: 2026-07-13 · Owner: Shannon Brian Kelley · Maintainers: owner
(architect/QA) + AI coding assistant._

## 1. In scope

- A **native Windows desktop workstation** for one user: reading
  (docx/pdf/md/txt/rtf/html) with accessibility-first rendering and TTS,
  Whisper voice dictation, study workspace (Notes / Topics / Glossary /
  Commentary / Journal / Matrix / Planner), personal-development dashboard
  (goals, habits, streaks, focus, time audit), the finance suite, and the
  Library with zone-tagged excerpts.
- **Neurodivergent-first design laws** (Working-With-The-Architect §3) as
  binding requirements, not preferences.
- **Local-first, single user**: one SQLite file, files never leave the
  laptop, archive-never-delete everywhere.
- The **engineering discipline itself**: functional core (`lyceum/`) with
  headless tests, design-law linter, additive-only migrations, the wiki as
  the system's control loop, and the
  [four-station mirror](wiki/Development-Workflow.md).
- Evidence-based behavioral features **only after** passing
  `clinical-science-gate`; study features per `learning-science`.
- **One optional outbound lookup** (added by logged scope change
  2026-12-01, Falcon One signed): an owner-triggered DuckDuckGo query from
  the AI chat, reached only by an explicit trigger phrase or `/web`, which
  prints the query it actually sent. Bounded on purpose — no account, no
  key, no telemetry, no background traffic, nothing cached, and every
  other feature works with the network unplugged. It fetches RESULTS for
  the owner to read and file himself; the local 3B model is not asked to
  read a page, which it cannot do (measured 2026-12-01). If the lookup
  fails it says so out loud rather than answering from the model's
  training data.
- **Optional BYOK Gemini API client (Stage 1)** (added by logged scope
  change 2026-12-31, owner authorized): an opt-in cloud mode in AI Chat
  calling Google's Interactions API (`gemini-helium`) via the optional
  `google-genai` SDK using the owner's own `GEMINI_API_KEY` environment
  variable, with clipboard screenshot paste and image/PDF attachment
  support. Strictly bounded: **Local Ollama stays the default**, every
  request passes `store=False`, the key is never written to Git,
  OneDrive, `HANDOFF_STATE.json`, or `study.db`, core `lyceum/` stays
  100% Python standard library, and the entire app remains 100% usable
  offline when `google-genai` or `GEMINI_API_KEY` is absent.

## 2. Out of scope (explicit)

- **Cloud services, accounts, telemetry, or any network dependency** for
  core function (the localhost platform link is optional and degrades
  gracefully). Amended 2026-12-01 (DuckDuckGo lookup) and 2026-12-31
  (optional BYOK Gemini API client in AI Chat, `Assistant-Notes.md` §5):
  see §1, final two bullets. The bar is unchanged for everything else —
  no mandatory accounts, no telemetry, no feature that stops working when
  the laptop is offline.
- **Multi-user, sync-server, or mobile** versions.
- **macOS / Linux ports** (declared descope for v1.0; Tk keeps the door
  open, nothing is built for it).
- **Executing financial transactions** — the money tools compute and cue;
  they never move money. Bill Sentinel cannot pay bills and says so.
- **Clinical claims or diagnosis** — the software is scaffolding
  (external memory, cues, automation-tracking), never treatment.
- **Non-stdlib runtime dependencies for core logic** (`lyceum/` is
  standard-library only; optional parsers/voice degrade gracefully).
- The **2.0 Tauri re-platform** (parked in `ROADMAP_2.0_GAMIFICATION.md`
  by the "stay the course" decision).

## 3. Acceptance criteria (how "done" is known)

- Every feature ships through the `sentinel-sprint` pipeline: pure kernel →
  headless tests green BEFORE UI → visible feedback wired → smoke under a
  real `mainloop()` → design-law linter green → paperwork current.
- The full suite is green at every merge to `main`; CI proves it on
  Python 3.11 and 3.13.
- The owner can perform each shipped workflow on his real ~1097×617
  display — a control that does nothing is a defect.
- GitHub and all three local checkouts verify at the same commit hash.

## 4. Lifecycle target

- **Horizon: 5–10 years** as a daily-use tool, single owner, maintained by
  owner + AI assistant.
- **Stack chosen for that horizon**: CPython + Tkinter + SQLite — all with
  multi-decade stability records; documented runtime (Python 3.11+, 3.13
  tested). Optional dependencies are isolated behind try/except and the app
  runs without them.
- **Rebuildability**: `Rebuild-Blueprint.md` + `Database-Schema.md` +
  README must stay sufficient for a from-scratch reconstruction
  (estimated 8–12 sessions — documentation as disaster insurance).
- **Named structural risk + seam**: the single-file Tk shell
  (~26k lines). The decomposition seam is documented in
  `Feature-Catalog.md` — each `open_*` family lifts into its own module on
  the `lyceum/` pattern when the time comes. Named here while it is cheap.
