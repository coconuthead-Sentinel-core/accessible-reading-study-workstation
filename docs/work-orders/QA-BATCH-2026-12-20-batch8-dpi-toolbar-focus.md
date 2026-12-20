# Work Order — QA Batch 8 (`Q47`–`Q48`): High-DPI Toolbar Settle & Extended Focus Card

- **Date:** 2026-12-20
- **Branch:** `antigravity/qa-batch8-dpi-toolbar-focus-2026-12-20`
- **Owner request / QA evidence:** Live on-site QA screenshots on Windows 175% High-DPI (`1920 × 1080`, `tk scaling ≈ 2.336`):
  1. **Q47 (Squashed Row-1 dropdown pills & clipped `Highlight → H`):** Row-1 `OptionMenu` pills under `Quality`, `Scope`, `Highlight`, and `Voice` collapsed to `~6 px` tall and `Read` froze at `270 × 78` (clipping `Highlight` to `H`).
  2. **Q48 (Clipped & cramped `Focus` card):** Hardcoded `width=308, height=38` with `pack_propagate(False)` chopped Line 1 and sliced Line 2 in half at 175% High-DPI (`Segoe UI 10 bold` needs `31 px/line`, `62 px` for 2 lines); owner asked to extend both width and height of the `Focus` card for comfortable reading.

---

## Scope Statement (`scope-first`)

### In Scope
1. **Pure kernel (`lyceum/toolbar_layout.py`):**
   - `FocusBoxSpec` + `focus_box_geometry(linespace, char_width, lines=2, chars_per_line=43)` computing DPI-scaled width, height, and wraplength from real font metrics (zero hardcoded unscaled pixels).
   - `fit_focus_lines(text, max_width, measure_fn, max_lines=2)` greedy word-wrapping with clean `…` overflow trim so rendered text mathematically cannot exceed `max_lines` or clip vertically at any DPI.
   - `items_signature(strip_width, items)` pure layout-settle signature comparing strip width plus every child's `(key, width, height, tier)` so `_FlowFrame` detects width-only or delayed child-height growth even when `total_h` did not change.
2. **UI wiring (`sentinel_personal_development.py`):**
   - `_FlowFrame`: flush `update_idletasks()` before measuring in `finalize()`; never pre-freeze `_last_h` before `_on_reflow`; track `_last_sig` via `items_signature()` and run bounded `after_idle` + `<Map>` settle re-checks so 5-layer nested `OptionMenu` pickers never freeze at stale partial `(reqwidth, reqheight)`.
   - `Focus` card (`_build_floating_toolbar_widgets` & `_refresh_session_end_button`): size `focus_box` from real `tkfont.Font("Segoe UI", 10, "bold")` metrics (`43 × char_width` wide, `2 × linespace + 8` tall — `~602 × 70 px` at 175% DPI, `~344 × 42 px` at 100% DPI), and fit displayed text through `fit_focus_lines()` on creation and every live focus update.
3. **Tests & Visual Verification:**
   - Headless unit tests in `tests/test_toolbar_layout.py`.
   - Real-Tk measurement gates in `tests/test_toolbar_groups.py` at **both** 100% DPI and 175% High-DPI (`tk scaling 2.333`) verifying every dropdown `shell` height, zero card width/height clipping, and zero `Focus` label vertical clipping.
   - Live High-DPI `PrintWindow` captures (Main, Study, Undocked).
   - Full `scripts/ci_test_gate.py` (`0` failures, `0` errors, `0` skips) and permanent shop records (`Sentinel-Fix-Log.md`, `FOREMAN_LOG_2026-12-20.md`, `Shop-Punch-List.md`, `CHANGELOG.md`, `Engineering-Index.md`).

### Out of Scope
- Changing toolbar group order, colors, or Row-1/Row-2 tier membership.
- Touching live `%USERPROFILE%` database or unrelated rooms.

---

## Pseudocode (Written Before Code — `classroom-code` & `sentinel-fix-log`)

### Q47 — `_FlowFrame` Child-Settle Reflow
```text
function items_signature(strip_width, items):
    return (int(strip_width), tuple((it.key, it.width, it.height, it.tier) for it in items))

class _FlowFrame:
    on init:
        _last_h = 0
        _last_sig = None
        _settle_id = None
        _settle_burst = 0
        bind <Configure> -> _reflow
        bind <Map>       -> _schedule_settle(reset_burst=True)

    method finalize():
        update_idletasks()                         # let nested OptionMenu shells propagate first
        items, _ = _measure_items()
        total_w, total_h = natural_tiered_size(items, hpad, vpad)
        configure(width=total_w, height=total_h)
        if winfo_width() <= 1:
            if total_h != _last_h:
                _last_h = total_h
                notify _on_reflow(total_h)
            _schedule_settle(reset_burst=True)
            return
        _reflow()
        _schedule_settle(reset_burst=True)

    method _reflow():
        width = winfo_width()
        if width <= 1: return
        items, widgets = _measure_items()
        placed, total_h = place_tiered_flow(items, strip_width=width, hpad=hpad, vpad=vpad)
        for p in placed:
            place widgets[p.key] at (p.x, p.y, p.width, row_or_req_h)
        if total_h != _last_h:
            _last_h = total_h
            configure(height=total_h)
            notify _on_reflow(total_h)
        sig = items_signature(width, items)
        if sig != _last_sig:
            _last_sig = sig
            _schedule_settle(reset_burst=False)    # re-check once idle in case any picker grows

    method _schedule_settle(reset_burst):
        if reset_burst: _settle_burst = 0
        if _settle_burst >= 6 or _settle_id is not None: return
        _settle_id = after_idle(_run_settle)

    method _run_settle():
        _settle_id = None
        if not winfo_exists(): return
        _settle_burst += 1
        update_idletasks()
        width = winfo_width()
        if width <= 1: return
        items, _ = _measure_items()
        if items_signature(width, items) != _last_sig:
            _reflow()
```

### Q48 — DPI-Scaled Extended `Focus` Card & 2-Line Pixel Fit
```text
function focus_box_geometry(linespace, char_width, lines=2, chars_per_line=43):
    ls = max(12, int(linespace))
    cw = max(6, int(char_width))
    n_lines = max(1, int(lines))
    box_w = max(300, int(round(cw * chars_per_line)))
    box_h = ls * n_lines + 8
    wrap_w = max(120, box_w - 12)
    return FocusBoxSpec(width=box_w, height=box_h, wraplength=wrap_w, max_lines=n_lines)

function fit_focus_lines(text, max_width, measure_fn, max_lines=2):
    clean = collapse_whitespace(text)
    if not clean: return ""
    words = clean.split(" ")
    lines = []
    idx = 0
    while idx < len(words) and len(lines) < max_lines:
        is_last = (len(lines) == max_lines - 1)
        cur = words[idx]
        idx += 1
        while idx < len(words):
            cand = cur + " " + words[idx]
            if measure_fn(cand) <= max_width:
                cur = cand
                idx += 1
            else:
                break
        if is_last and idx < len(words):
            # More words remain: trim cur cleanly so cur + "…" fits max_width
            cur = trim_with_ellipsis(cur, max_width, measure_fn)
        elif measure_fn(cur) > max_width:
            # Single giant token wider than box
            cur = trim_with_ellipsis(cur, max_width, measure_fn)
        lines.append(cur)
    return "\n".join(lines)

in BookReader:
    fobj = tkfont.Font(root=root, family="Segoe UI", size=10, weight="bold")
    spec = focus_box_geometry(fobj.metrics("linespace"), fobj.measure("n"),
                              lines=2, chars_per_line=43)
    focus_box = Frame(focus_row, width=spec.width, height=spec.height)
    focus_box.pack_propagate(False)
    focus_lbl = Label(focus_box, font=fobj, wraplength=spec.wraplength, anchor="w", justify=LEFT)
    on create and on every _refresh_session_end_button(state):
        raw = format_focus_banner(task, active, max_chars=240)
        fitted = fit_focus_lines(raw, spec.wraplength, fobj.measure, max_lines=spec.max_lines)
        _ftb_focus_var.set(fitted)
```
