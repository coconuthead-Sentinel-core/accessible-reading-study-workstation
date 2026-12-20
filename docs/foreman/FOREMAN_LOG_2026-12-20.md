# Shop Foreman Handoff Log — 2026-12-20

**Active Project:** Sentinel Forge — Personal Development (sole active project per 2026-12-15 owner decision)
**Outgoing Foreman:** Falcon (Antigravity)
**Purpose:** Single-page shift handoff so any coding assistant (Antigravity, Claude, Codex, ChatGPT, Grok) stepping into the Shop Foreman role has the exact branch state, High-DPI root-cause findings, verified CI gate proof, and next QA checklist in 30 seconds.

---

## 1. Current Verified Baseline

- **Latest branch & stack:** `antigravity/qa-batch8-dpi-toolbar-focus-2026-12-20` (built over Batch 7 `b827199` → Batch 6 `b6e2e76` / Nano Banana blueprint `e682c95` → Batch 5 `8ecd431` → Batch 4 `0795571` → Batch 3 `4f413a0` → Batch 2 `1143bf9` → Batch 1 `82f5b64` → Toolbar `e35b5bb`).
- **Live install sync:** `%USERPROFILE%\OneDrive\Sentinel personal development` synced to `antigravity/qa-batch8-dpi-toolbar-focus-2026-12-20`, with all **5 verified offline Piper `v1.0.0` voices** installed under `tts\voices\` (`Amy`, `Ryan high`, `Joe`, `Cori`, `Alan`).
- **CI Test Gate (mandatory runner — never trust bare `pytest` or raw skip counts):**
  - `%LOCALAPPDATA%\Programs\Python\Python313\python.exe scripts/ci_test_gate.py`
  - **Latest verified gate:** **`ran 1421 | failures 0 | errors 0 | skipped 0`** (`313.57 s`, isolated `$env:USERPROFILE`).
- **Preserved branches (DO NOT DELETE):**
  - `antigravity/reader-sash-lifecycle` (`9110a1a`)
  - `codex/grok-build-goal-carry-feedback` (`eed9af5`)

---

## 2. Batch 8 Root-Cause Record (`Q47`–`Q48`, Windows 175% High-DPI)

*Full ≤4-sentence proofs and reusable pseudocode live in [Sentinel-Fix-Log.md](../wiki/Sentinel-Fix-Log.md); work order in [QA-BATCH-2026-12-20-batch8-dpi-toolbar-focus.md](../work-orders/QA-BATCH-2026-12-20-batch8-dpi-toolbar-focus.md).*

| ID | Defect (Owner Live UAT) | Verified Root Cause | Permanent Fix & Guard |
| --- | --- | --- | --- |
| **Q47** | Row-1 dropdown pills (`Quality`, `Scope`, `Highlight`, `Voice`) squashed to `~6 px` tall and `Highlight` sliced to `H`; undocked floating toolbar stretched to `757 px` tall at 175% DPI | `_FlowFrame.finalize()` measured 5-layer nested `OptionMenu` pickers before idle propagation finished and `_reflow()` only re-ran on `total_h` changes (locking stale `place(270, 78)`); undocking mapped `Toplevel` at `200 px` wide before `_ftb_size_to_contents()` | Flush `update_idletasks()` before measuring in `finalize()`, detect any child `(w, h)` change via `items_signature()` with bounded `after_idle` + `<Map>` settle checks, call `finalize()` synchronously when docked, and withdraw the floating `Toplevel` until sized (`1452 × 233`). Guarded in `tests/test_toolbar_groups.py` + `tests/test_toolbar_layout.py`. |
| **Q48** | Row-2 `Focus` card chopped Line 1 and sliced Line 2 horizontally in half at 175% High-DPI | Hardcoded `width=308, height=38` with `pack_propagate(False)` while `Segoe UI 10 bold` requires `31 px/line` (`62 px` for 2 lines) under `enable_high_dpi_awareness()` | Replaced fixed pixels with live font-metric `focus_box_geometry(linespace, char_width, lines=2, chars_per_line=43)` (`602 × 70 px` at 175% DPI, `344 × 42 px` at 100% DPI) and pixel-aware 2-line wrapping `fit_focus_lines()`. Guarded by 175%-DPI real-Tk gate in `tests/test_toolbar_groups.py` + live High-DPI `PrintWindow` captures across Main, Study, and Undocked. |

### Standing High-DPI Shop Lesson (Carry Forward)
1. **`enable_high_dpi_awareness()` runs in `main()` before `tk.Tk()`**, so real owner runs operate at `1920 × 1080` physical pixels (`tk scaling ≈ 2.336`, ~1.75× font metrics), whereas bare test scripts default to `96 DPI`.
2. **Never hardcode pixel widths or heights under `pack_propagate(False)`** for text containers — always compute from `tkfont.Font.metrics("linespace")` and `font.measure("n")`.
3. **In shared-root real-Tk suites (`gui_base._shared_root()`):** changing `tk scaling` mid-process updates newly created `tkfont.Font` instances while tuple fonts (`("Segoe UI", 9)`) keep the cached scaling from the first test that referenced them; measure `OptionMenu` shells against each `om.winfo_reqheight()` so the gate stays strict without cross-test cache flake.

---

## 3. Next Live Owner QA Checks (After Restarting App)

1. **Floating Toolbar Row 1 (`Q47`):** Confirm `Quality`, `Scope`, `Highlight`, `Voice`, and `Speed` pills are full height and completely readable on Main, Study, and when Undocked (`⇱ Undock` → compact 2-row floating bar).
2. **Floating Toolbar Row 2 `Focus` Card (`Q48`):** Confirm your active sitting focus reads cleanly across two full, extended, unclipped bold lines right beside `Toolbar`.
3. **Batch 7 Study Notes (`Q43`–`Q44`):** Confirm `Format` shows `OpenDyslexic` cleanly and **🟢 Add** opens a fresh date-stamped Study Note while auto-saving unsaved text (with no leftover grey `＋ New` button).
4. **Remaining Batch 2 Rooms (when ready):** **🏰 City Gates**, **🎯 Goals**, **📋 Plan**, **💰 Treasury**, **📊 Track**.
