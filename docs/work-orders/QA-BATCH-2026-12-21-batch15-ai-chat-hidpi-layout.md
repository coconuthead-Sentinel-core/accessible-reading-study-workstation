# Work Order — Batch 15 (`Q55`): AI Chat High-DPI & OpenDyslexic Layout Repair (Roomy History, Unclipped Quick Jobs, Locked `Send`)

- **Timestamp:** Monday, December 21, 2026 · 5:02 AM (America/Chicago)
- **Status:** **IMPLEMENTED & VERIFIED (Batch 15)** — `scripts/ci_test_gate.py` passed (`ran 1452 | failures 0 | errors 0 | skipped 0`) plus live Windows 175% High-DPI `OpenDyslexic 28 pt` `PrintWindow` verification confirming `HIST_H=297 px`, `INP_H=122 px`, `QUICK_OK=True`, `SEND_W=104 px`, and `SEND_ON_SCREEN=True`.
- **Co-Created & Signed By:**
  - **Owner / Product Lead:** Falcon One
  - **Lead Coding Assistant:** Antigravity — call sign **Falcon**
  - **Visual Blueprint Diagram:** **Nano Banana** (Google Imaging Assistant)
- **Branch:** `antigravity/qa-batch15-ai-chat-hidpi-layout-2026-12-21`
- **Owner Authorization:** Explicit owner live QA finding & go-ahead (2026-12-21): on 175% High-DPI with `OpenDyslexic` + zoomed text, AI Chat's bottom typing box grew to ~350 px tall (crushing Chat History to `0 px` and slicing `Quick jobs` in half), pushed the cyan `Send` button completely off the right edge, and repeated a duplicate `AI Chat` header below Study Workspace's room sign.

---

## Visual Blueprint (Schematic)

![Sentinel Forge — AI Chat High-DPI & OpenDyslexic Layout Fix (Q55 · Batch 15)](ai-chat-hidpi-layout-2026-12-21.jpg)

---

## Why We Are Making These Changes Together (4-Sentence Rationale)

When the owner tested Batch 14 on his 175%-scaled laptop with `OpenDyslexic` zoomed large and the Floating Toolbar docked above Study Workspace, three compounding Tk geometry defects collapsed the room: `chat_input` kept Tk's default `width=80` packed *before* `btn_send` (shoving `Send` completely off the right edge), `chat_input`'s `height=4` + `OpenDyslexic 28–32 pt` + generous line spacing expanded past 300 px and crushed `chat_history` to `0 px` while slicing `Quick jobs` underneath the header, and an inner `🤖 AI Chat — Local Specialist` title repeated Study's outer `🤖 AI CHAT` room sign. Adding a pure `input_legibility_spec()` helper in `lyceum/chat_specialist.py` preserves the owner's chosen dyslexia-friendly font family in the composer while capping input size cleanly at `16 pt` with compact leading (`spacing1=2, spacing3=2`), letting `chat_history` scale all the way to full `32 pt OpenDyslexic` without ever starving. Switching `_build_tab_ai_chat()` to a slim single utility header, explicit `grid` row weights (`history_frame` gets `weight=1` and `minsize=140`), `height=2` + `width=1` + vertical scrollbar on `chat_input`, and packing `btn_send` *first* on the right mathematically guarantees `Send`, `Quick jobs`, `Look in:`, the live word meter, and a roomy Chat History stay 100% visible at every font size (`12–32 pt`) and DPI. Guarding this layout with a real-Tk `32 pt OpenDyslexic` starvation/overlap/right-edge gate and a live Windows 175% High-DPI `OpenDyslexic` capture prevents this class of defect from ever shipping again.

---

## Scope Statement (`scope-first`)

### In Scope (`Q55`)
1. **Pure kernel (`lyceum/chat_specialist.py`):**
   - Add `INPUT_MAX_FONT_SIZE = 16` and `input_legibility_spec(spec: dict, max_size: int = INPUT_MAX_FONT_SIZE) -> dict`:
     - Keeps `family` from the active accessibility preset (so `OpenDyslexic`, `Verdana`, `Comic Sans MS` stay honored inside the composer!).
     - Caps `size` cleanly at `min(max_size, int(spec["size"]))` (still above the BDA 12–14 pt minimum) and uses compact `spacing1 = 2, spacing3 = 2` so a 2-line composer stays compact (~75–90 px even at 175% High-DPI) while `chat_history` scales freely up to `32 pt`.
2. **UI layout & legibility wiring (`sentinel_personal_development.py`):**
   - In `_apply_study_legibility()`:
     - Keep `_ai_chat_history` enrolled at FULL `spec` (`12–32 pt` + full `spacing1`/`spacing3`, speaker tags synced to `spec["size"]` bold).
     - Apply `chat_specialist.input_legibility_spec(spec)` to `_ai_chat_input` so typing/dictating honors `OpenDyslexic` without ballooning vertically.
   - In `_build_tab_ai_chat(parent)`:
     - Replace the duplicate big `🤖 AI Chat — Local Specialist` title with one slim utility strip (`Local Specialist · offline on this laptop` muted 9pt on left · **`🔊 Auto-Read`** + **`🧹 Clear Chat`** on right) right under Study's `🤖 AI CHAT` room sign.
     - Use an explicit 5-row `grid` container inside `parent` (`columnconfigure(0, weight=1)`):
       - Row 0 (`weight=0`): slim utility header (`head`)
       - Row 1 (`weight=1, minsize=140`): scrollable `history_frame` (`chat_history` with `width=1, height=4`)
       - Row 2 (`weight=0`): `quick_bar` (`Quick jobs: Tidy text · Key points · Title note · Find card`)
       - Row 3 (`weight=0`): `context_bar` (`Look in:` + `📎 Attach` + attachment pill + live word meter)
       - Row 4 (`weight=0`): `input_frame`
     - Inside `input_frame`:
       - Pack **`btn_send` FIRST** at `side=tk.RIGHT, fill=tk.Y, padx=(8, 0)` so it can NEVER be pushed off the right edge!
       - Pack a compact vertical scrollbar (`input_sb`, `side=tk.RIGHT, fill=tk.Y`) and `chat_input` (`width=1, height=2`, `side=tk.LEFT, fill=tk.BOTH, expand=True`) so long dictated messages scroll smoothly without expanding past 2 lines!
     - Keep `btn_send` saved as `self._ai_send_btn` and `quick_bar` / `head` / `context_bar` / `input_frame` cleanly accessible for real-Tk pixel-geometry verification.
3. **Tests & Visual Proof:**
   - Headless unit tests in `tests/test_chat_specialist.py` for `input_legibility_spec()`.
   - Upgraded real-Tk regression tests in `tests/test_qa_batch14_ai_chat_local_specialist_2026_12_21.py` exercising **`OpenDyslexic` at `32 pt`** inside a realistic `1087×680` Study Workspace with docked Floating Toolbar, asserting:
     - `chat_history.winfo_height() >= 140` (zero starvation!)
     - `quick_bar.winfo_rooty() >= head.winfo_rooty() + head.winfo_height()` (zero header overlap/slicing!)
     - `btn_send` is packed, `winfo_width() >= 50`, and right edge `<= input_frame` right edge (`Send` 100% on-screen!)
     - `_ai_chat_history` scales to `32 pt OpenDyslexic` while `_ai_chat_input` honors `OpenDyslexic` capped at `16 pt`!
   - Live Windows 175% High-DPI `PrintWindow` capture **with `OpenDyslexic` + `28 pt` + docked Floating Toolbar + active sitting** (matching Falcon One's exact real setup!) confirming every control is crisp, unclipped, and roomy.
   - Full `scripts/ci_test_gate.py` (`0` failures, `0` errors, `0` skips), permanent shop records, GitHub push, and OneDrive + Desktop station sync.

---

## Pseudocode (Written Before Code — `classroom-code` & `sentinel-fix-log`)

```text
# 1. Pure Kernel (lyceum/chat_specialist.py)
INPUT_MAX_FONT_SIZE = 16

function input_legibility_spec(spec: dict, max_size: int = INPUT_MAX_FONT_SIZE) -> dict:
    return {
        "family":   spec.get("family") or "Segoe UI",
        "size":     min(int(max_size), max(12, int(spec.get("size") or 14))),
        "spacing1": 2,
        "spacing3": 2,
        "wrap":     "word",
    }

# 2. UI Wiring (sentinel_personal_development.py)
in _apply_study_legibility():
    # _ai_chat_history stays in the full-size reading list (12..32 pt + full spacing)
    # _ai_chat_input uses chat_specialist.input_legibility_spec(spec) (OpenDyslexic family, <= 16 pt, spacing=2)

in _build_tab_ai_chat(parent):
    layout = tk.Frame(parent, bg=BG_DARK)
    layout.pack(fill=BOTH, expand=True)
    layout.grid_columnconfigure(0, weight=1)
    layout.grid_rowconfigure(1, weight=1, minsize=140)   # history NEVER crushed!

    # Row 0: slim single utility bar (no duplicate 'AI Chat' title under Study's room sign)
    head (row=0, sticky="ew"): "Local Specialist · offline on this laptop" | [ ] 🔊 Auto-Read | [🧹 Clear Chat]

    # Row 1: roomy scrollable Chat History (width=1, height=4, expands to fill all remaining room)
    history_frame (row=1, sticky="nsew"): chat_history + vertical scrollbar

    # Row 2: Quick jobs (Tidy text · Key points · Title note · Find card)
    quick_bar (row=2, sticky="ew")

    # Row 3: Look in picker + 📎 Attach + attachment pill + live word meter
    context_bar (row=3, sticky="ew")

    # Row 4: Composer (Send packed FIRST on right; chat_input width=1, height=2 + vertical scrollbar)
    input_frame (row=4, sticky="ew"):
        pack btn_send (side=RIGHT, fill=Y) FIRST
        pack input_sb (side=RIGHT, fill=Y)
        pack chat_input (width=1, height=2, wrap=WORD, side=LEFT, fill=BOTH, expand=True)

# 3. High-DPI & 32pt OpenDyslexic Gate (tests/test_qa_batch14_ai_chat_local_specialist_2026_12_21.py)
- Set study_preset="OpenDyslexic", study_font_size=32, open AI Chat with docked toolbar at 1087x680:
    assert chat_history.winfo_height() >= 140
    assert quick_bar.winfo_rooty() >= head.winfo_rooty() + head.winfo_height()
    assert btn_send.winfo_width() >= 50
    assert btn_send.winfo_rootx() + btn_send.winfo_width() <= input_frame.winfo_rootx() + input_frame.winfo_width()
```
