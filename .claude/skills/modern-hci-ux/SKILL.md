---
name: modern-hci-ux
description: Modern university-level Computer Science, Human-Computer Interaction (HCI), Microsoft Fluent 2 / Windows App Design, WCAG 2.2 AA accessibility, data-integrity, and Microsoft Store IP/readiness rules for Sentinel Forge. Use before designing, reviewing, or refactoring ANY screen, widget, layout, label, or user workflow.
---

# Modern HCI, Classroom CS & Microsoft Windows App Standards

Permanent design and engineering law authorized by the owner (Q70, 2026-12-23).
Every screen, dialog, label, and workflow in Sentinel Forge must satisfy modern
university Computer Science & HCI textbooks alongside Microsoft's open-source
Windows App Design / Fluent 2 guidelines and WCAG 2.2 AA accessibility rules.

---

## 1. Textbook & Open-Source Anchors (Verify Against These First)

- **Interaction Design:** Helen Sharp, Jennifer Preece & Yvonne Rogers,
  *Interaction Design: Beyond Human-Computer Interaction* (6th ed., 2023).
- **Conceptual Models & Affordances:** Don Norman, *The Design of Everyday
  Things* (Revised & Expanded ed.) — clear signifiers, immediate feedback,
  natural mapping, constraints that prevent error.
- **UI Engineering & Eight Golden Rules:** Ben Shneiderman et al., *Designing
  the User Interface* (6th ed.) — strive for consistency, offer informative
  feedback, permit easy reversal of actions, reduce short-term memory load.
- **Usability Heuristics:** Jakob Nielsen's 10 Usability Heuristics (Nielsen
  Norman Group) — visibility of system status, match between system and the
  real world, user control & freedom, consistency & standards, error
  prevention, recognition rather than recall.
- **Microsoft Windows App Guidelines & Fluent 2 Design System:**
  Open-source Microsoft Learn *Design guidelines for Windows apps* & Fluent 2 —
  Command Bar consistency, Master–Detail list layout (Microsoft To Do pattern),
  responsive DPI-aware layouts (`100%–200%`), clear focus visuals, and
  Store-compliant safe system boundaries.
- **Accessibility:** W3C **WCAG 2.2 Level AA** (≥ 4.5:1 normal text contrast,
  ≥ 3:1 large text/UI contrast, keyboard navigability, readable scaling) +
  British Dyslexia Association (BDA) Style Guide (left-aligned, generous line
  spacing, dyslexia-friendly font choices including `OpenDyslexic`, no
  all-caps prose blocks).
- **Information Visualization:** Stephen Few, *Information Dashboard Design*
  (2nd ed.) — uncluttered horizontal bar comparisons sorted by value, zero
  overlapping chart labels, high data-ink ratio.
- **Database Integrity:** Silberschatz, Korth & Sudarshan, *Database System
  Concepts* (7th ed.) — ACID transactions for multi-step writes, single source
  of truth, additive migrations, non-destructive archiving over silent data
  loss.

---

## 2. Mandatory UI & Architecture Laws

### 2.1 One Command Home Base (Consistency & Zero Duplicate CRUD Buttons)
- Every dockable room registers with the **Universal Follow-Me Floating
  Toolbar** (`_register_dockable_room(key, win, actions=...)`).
- Clicking into any dockable room moves the docked toolbar smoothly to that
  room (unless the user explicitly clicked `⇱ Undock`, or the room is a calm
  distraction-free mode in `NON_DOCKABLE_ROOMS`, e.g. `Focus Block` or the
  `Your Vision` slideshow).
- **No duplicate CRUD buttons:** When a room is served by the Traffic Light
  (`🟢 Add · 🟡 Save · 🔴 Delete`), remove competing inline/bottom `Add`,
  `Save`, and `Delete` buttons unless it is a **Master–Detail** split pane
  (Microsoft To Do pattern: one subtle left-sidebar `+ New <container>` button
  creates a container, while the Traffic Light handles steps/items & Delete).
- **Anti-Hijack Contract:** Background windows (e.g. an open Study Notes
  window behind Goals or Plan) MUST NEVER steal Traffic Light actions from the
  actively docked room.

### 2.2 Non-Destructive Completion & Reversal (Safe Delete / Archive)
- Checking off a finished goal/task records the completion in history/archive
  rather than silently erasing proof of work.
- `🔴 Delete` ALWAYS asks confirmation (parented to the active window!) or
  uses safe Recycle Bin / soft-archive, and announces the result visibly in
  the room's status line.
- Never leave an orphaned `delete` helper unattached to any button or menu.

### 2.3 Responsive High-DPI Geometry (`100%–200%` + `OpenDyslexic`)
- **Zero frozen pixel widths:** Every scrolled `Canvas` inner frame binds
  `<Configure>` to update `canvas.itemconfigure(win_id, width=e.width)` and
  `scrollregion`. Never freeze card or wrap lengths at creation time
  (`w - 56` without `<Configure>` is a defect).
- **Every scrollable area has a scrollbar AND `<MouseWheel>` binding** routed
  safely when hovering over the area and its children.
- **Never use `-topmost` on content/media windows** (e.g., slideshows or
  popups) that would block the user's taskbar or other windows.
- **Contrast check:** Never hardcode `fg="white"` on accent buttons; compute
  WCAG-compliant contrast ink via `_ink(bg)` (≥ 4.5:1).
- **Clipboard & Listbox hygiene:** Every `tk.Entry` / `tk.Text` gets the
  right-click Cut/Copy/Paste/Select All menu (`_attach_clipboard_menu`), and
  every CRUD `tk.Listbox` sets `exportselection=False`.

### 2.4 Data Integrity (ACID & Local Resilience)
- Multi-statement writes (`DELETE` + `INSERT`, archive + clear, cross-table
  updates) MUST run inside a single `study_db.transaction()` /
  `_db_transaction()` block so a crash never leaves half-wiped user data.
- Imported media (e.g., Vision Board images) is copied into an app-managed
  local folder rather than storing fragile external Desktop/Downloads paths.
- Date inputs accept natural human dates via `_dates.normalise()` instead of
  rejecting anything outside strict `YYYY-MM-DD`.

### 2.5 Clean IP, Plain-English Naming & Microsoft Store Readiness
- **Zero living-author trademarks or branded coaching phrases in UI or default
  data** (no *Pomodoro*, *Lead/Lag Measures* 4DX, *Quadrant II*,
  *Back-From-The-Future*, *Blue-Sky*, *Habit Stacker*, *Never Miss Twice*,
  *Latte Factor*, *All Seasons*, *Save More Tomorrow*, *PAW/UAW*, *Dream
  Bucket*, *Critical Mass*, or trademarked living-author default quotes).
- **Plain-English textbook labels** matching standard college coursework and
  the room's own hub card name — never mismatch hub button title vs. window
  title, and never show internal code shorthand like `(Z)` or `(B)`.
- **No pop-neuroscience or unlicensed financial/medical claims** (enforced
  jointly with `clinical-science-gate`).
- **Store-safe system boundaries:** Never require Administrator/UAC elevation
  or silent system-file edits (`hosts`) for core features; any optional
  advanced system action must be clearly labeled as optional and never block
  normal standard-user operation.
