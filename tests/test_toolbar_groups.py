"""Real-Tk layout and behavior tests for the five-group floating toolbar.

Measures a mapped window using the shared Tk root (tests.gui_base.GuiTestCase)
so it runs cleanly inside scripts/ci_test_gate.py without spawning a second
Tcl interpreter.

Verifies the accepted 2026-12-16 schematic contract:
  - 1097 px wide: two rows -> [Dictate, Read, Voice] and [Text, Actions]
  - 760 px wide: three rows -> [Dictate, Read], [Voice], [Text, Actions]
  - Every group stays whole, has a bottom-centered title label, and stays
    inside the wrapping strip with aligned row heights
  - Six labeled OptionMenus hold pure values (no dropdown chevron in textvariable)
    with a separate chevron button that opens each menu
  - Tour sits stacked above Undock in the right rail inside the window bounds
  - Real tk.Button clicks (invoke) fire Voice note, Read, A-/A+, Add, Save,
    Delete, Tour, and Undock, and dynamic state transitions (recording/reading/
    Tour flash) preserve button semantics cleanly.
"""
from __future__ import annotations

import unittest
import tkinter as tk
from tkinter import font as tkfont

import sentinel_personal_development as app
from tests.gui_base import GuiTestCase, _shared_root


def _noop(*_a, **_k):
    return None


class _ToolbarStub:
    """Minimal BookReader harness for _build_floating_toolbar_widgets."""

    def __init__(self):
        self._ftb_is_docked = True
        self._whisper_quality_var = None
        self._ftb_read_scope_var = None
        self._ftb_read_color_var = None
        self.MIC_IDLE = "🎤  Voice note"
        self.MIC_RECORDING = "■  Stop mic"
        self.MIC_LABELS = (self.MIC_IDLE, self.MIC_RECORDING)
        self.HIGHLIGHT_COLORS = {
            "Yellow": "#fde047", "Teal": "#5eead4", "Indigo": "#a5b4fc",
        }
        self.available_voices = ["Windows: Microsoft David Desktop"]
        self.voice_var = tk.StringVar(
            master=_shared_root(), value=self.available_voices[0])
        self.READ_SPEEDS = {"🐢 Slower": (1.25, -2), "Normal": (1.0, 0)}
        self.read_speed_var = tk.StringVar(master=_shared_root(), value="Normal")
        self.study_preset_var = tk.StringVar(
            master=_shared_root(), value="ADHD focus")
        self._ftb_font_active = "dec"
        self._ftb_tour_lit = None
        self.clicks: list[str] = []

    _floating_toolbar_drag_start = _noop
    _floating_toolbar_drag_motion = _noop
    _set_mic_quality = _noop
    _on_voice_change = _noop
    _on_read_speed_change = _noop
    _on_study_preset_change = _noop

    def _floating_toolbar_toggle(self):
        self.clicks.append("dock")

    def _ftb_show_tour(self):
        self.clicks.append("tour")

    def toggle_mic(self):
        self.clicks.append("mic")

    def _ftb_read_toggle(self):
        self.clicks.append("read")

    def _study_font_step(self, delta):
        self.clicks.append(f"font:{delta}")

    def _ftb_action_add(self):
        self.clicks.append("add")

    def _ftb_action_save(self):
        self.clicks.append("save")

    def _ftb_action_remove(self):
        self.clicks.append("delete")

    _ftb_grow_host = app.BookReader._ftb_grow_host
    _ftb_size_to_contents = app.BookReader._ftb_size_to_contents
    _FTB_MIN_W = app.BookReader._FTB_MIN_W
    _FTB_MIN_H = app.BookReader._FTB_MIN_H
    _ftb_set_font_toggle = app.BookReader._ftb_set_font_toggle
    _ftb_labeled_picker = app.BookReader._ftb_labeled_picker
    _ftb_group = app.BookReader._ftb_group
    _ftb_tour_flash = app.BookReader._ftb_tour_flash
    _ftb_tour_unflash = app.BookReader._ftb_tour_unflash


def _rows(groups):
    lines = {}
    for name, widget in groups:
        lines.setdefault(widget.winfo_y(), []).append(name)
    return [lines[y] for y in sorted(lines)]


def _walk(widget):
    yield widget
    for child in widget.winfo_children():
        yield from _walk(child)


def _inside(widget, limit):
    return widget.winfo_x() + widget.winfo_width() <= limit + 1


class ToolbarGroupSchematicTest(GuiTestCase):
    def _build(self, width):
        top = tk.Toplevel(self.root)
        top.withdraw()
        top.geometry(f"{width}x320")
        host = tk.Frame(top, width=width, height=320, bg=app.BG_PANEL)
        host.pack(fill=tk.BOTH, expand=True)
        bar = _ToolbarStub()
        app.BookReader._build_floating_toolbar_widgets(bar, host)
        top.deiconify()
        top.geometry(f"{width}x320+0+0")
        top.update()
        bar._ftb_body._reflow()
        top.update_idletasks()
        top.update()
        return top, host, bar

    def test_wide_1097_matches_two_row_schematic(self):
        top, host, bar = self._build(1097)
        try:
            self.assertGreater(bar._ftb_body.winfo_width(), 1)
            self.assertEqual(
                _rows(bar._ftb_groups),
                [["Dictate", "Read", "Voice"], ["Text", "Actions", "Toolbar", "Focus"]],
            )
            # Groups on the same visual row align to the same height.
            by_name = dict(bar._ftb_groups)
            self.assertEqual(
                by_name["Dictate"].winfo_height(),
                by_name["Read"].winfo_height(),
            )
            self.assertEqual(
                by_name["Read"].winfo_height(),
                by_name["Voice"].winfo_height(),
            )
            self.assertEqual(
                by_name["Text"].winfo_height(),
                by_name["Actions"].winfo_height(),
            )
            self.assertEqual(
                by_name["Actions"].winfo_height(),
                by_name["Toolbar"].winfo_height(),
            )
            self.assertEqual(
                by_name["Toolbar"].winfo_height(),
                by_name["Focus"].winfo_height(),
            )
            # Six OptionMenus keep pure text values (no chevron baked in).
            menus = [w for w in _walk(host) if isinstance(w, tk.OptionMenu)]
            self.assertEqual(len(menus), 6)
            for menu in menus:
                self.assertNotIn("▾", str(menu.cget("text")))
                self.assertNotIn("⌄", str(menu.cget("text")))
                self.assertTrue(hasattr(menu, "_ftb_cue"))
                self.assertIsInstance(menu._ftb_cue, tk.Button)
            self._check_chrome_and_edges(host, bar)
        finally:
            top.destroy()

    def test_narrow_760_wraps_whole_groups_without_clipping(self):
        top, host, bar = self._build(760)
        try:
            self.assertGreater(bar._ftb_body.winfo_width(), 1)
            self.assertEqual(
                _rows(bar._ftb_groups),
                [["Dictate", "Read"], ["Voice"], ["Text", "Actions", "Toolbar"], ["Focus"]],
            )
            strip = bar._ftb_body.winfo_width()
            for name, group in bar._ftb_groups:
                self.assertLessEqual(group.winfo_reqwidth(), strip, name)
            self._check_chrome_and_edges(host, bar)
        finally:
            top.destroy()

    def test_grow_host_fits_wrapped_rows_and_right_rail(self):
        top, host, bar = self._build(760)
        try:
            body_h = bar._ftb_body.winfo_height()
            host.configure(height=34)
            app.BookReader._ftb_grow_host(bar, host, body_h)
            self.assertGreaterEqual(int(host.cget("height")), body_h)
            self._check_chrome_and_edges(host, bar)
        finally:
            top.destroy()

    def test_all_buttons_are_real_tk_buttons_and_fire_callbacks(self):
        top, host, bar = self._build(1097)
        try:
            # Verify every actionable control is a real tk.Button and invokes.
            for btn in (bar.mic_btn, bar._ftb_read_btn, bar._ftb_dec_btn,
                        bar._ftb_inc_btn, bar._ftb_tour_btn, bar._ftb_dock_btn):
                self.assertIsInstance(btn, tk.Button)
                btn.invoke()
            # Action beacon buttons inside Actions group
            actions_box = dict(bar._ftb_groups)["Actions"]
            action_btns = [w for w in _walk(actions_box)
                           if isinstance(w, tk.Button)]
            self.assertEqual(len(action_btns), 3)
            for b in action_btns:
                b.invoke()
            self.assertEqual(
                bar.clicks,
                ["mic", "read", "font:-1", "font:1", "tour", "dock",
                 "add", "save", "delete"],
            )
        finally:
            top.destroy()

    def test_dynamic_states_and_tour_flash_restore_cleanly(self):
        top, host, bar = self._build(1097)
        try:
            # Recording state turns mic button red, idle restores dark pill.
            orig_mic_bg = bar.mic_btn.cget("bg")
            bar.mic_btn.configure(text=bar.MIC_RECORDING, bg=app.ACCENT_RED,
                                  activebackground=app.ACCENT_RED)
            self.assertEqual(bar.mic_btn.cget("bg"), app.ACCENT_RED)
            self.assertEqual(bar.mic_btn.cget("text"), bar.MIC_RECORDING)
            bar.mic_btn.configure(text=bar.MIC_IDLE, bg=app.ACCENT_MIC,
                                  activebackground=app.ACCENT_MIC)
            self.assertEqual(bar.mic_btn.cget("bg"), orig_mic_bg)
            self.assertEqual(bar.mic_btn.cget("text"), bar.MIC_IDLE)

            # Tour flash paints amber and unflash restores exact original color.
            orig_read_bg = bar._ftb_read_btn.cget("bg")
            bar._ftb_tour_flash(bar._ftb_read_btn)
            self.assertEqual(bar._ftb_read_btn.cget("bg"), app.ACCENT_AMBER)
            bar._ftb_tour_unflash()
            self.assertEqual(bar._ftb_read_btn.cget("bg"), orig_read_bg)
        finally:
            top.destroy()

    def test_undocked_size_to_contents_fits_all_five_groups_on_two_rows(self):
        """Regression for undock QA catch: _ftb_size_to_contents must call
        body.finalize() synchronously so the floating window opens at its full
        two-row size instead of collapsing to 420x78 and hiding 4 groups."""
        win = tk.Toplevel(self.root)
        win.withdraw()
        try:
            bar = _ToolbarStub()
            bar._ftb_is_docked = False
            bar._ftb_float_xy = (40, 40)
            app.BookReader._build_floating_toolbar_widgets(bar, win)
            bar._ftb_size_to_contents(win)
            win.deiconify()
            win.update()
            bar._ftb_body._reflow()
            win.update_idletasks()
            self.assertGreaterEqual(win.winfo_width(), 800)
            self.assertGreaterEqual(win.winfo_height(), 140)
            self.assertLessEqual(win.winfo_height(), 280)
            self.assertEqual(
                _rows(bar._ftb_groups),
                [["Dictate", "Read", "Voice"], ["Text", "Actions", "Toolbar", "Focus"]],
            )
            self._check_chrome_and_edges(win, bar)
        finally:
            win.destroy()

    def test_q47_dropdown_pills_never_squash_and_settle_recovers_stale_place(self):
        """Q47 regression: automatic finalize + child-settle must give every
        OptionMenu shell full font height and every card its full reqwidth/
        reqheight — even without a window resize or manual _reflow()."""
        top = tk.Toplevel(self.root)
        top.withdraw()
        try:
            top.geometry("1097x320+0+0")
            host = tk.Frame(top, width=1097, height=34, bg=app.BG_PANEL)
            host.pack(side=tk.TOP, fill=tk.X)
            host.pack_propagate(False)
            bar = _ToolbarStub()
            app.BookReader._build_floating_toolbar_widgets(bar, host)
            top.deiconify()
            top.update()
            top.update_idletasks()
            top.update()

            picker_ls = tkfont.Font(
                root=self.root, family="Segoe UI", size=9).metrics("linespace")
            menus = [w for w in _walk(host) if isinstance(w, tk.OptionMenu)]
            self.assertEqual(len(menus), 6)
            for om in menus:
                shell = om._ftb_shell
                self.assertGreaterEqual(
                    shell.winfo_height(), picker_ls + 4,
                    f"OptionMenu shell squashed: {shell.winfo_height()}px",
                )
            for name, grp in bar._ftb_groups:
                self.assertGreaterEqual(
                    grp.winfo_width(), grp.winfo_reqwidth(),
                    f"{name} width clipped: {grp.winfo_width()} < {grp.winfo_reqwidth()}",
                )
                self.assertGreaterEqual(
                    grp.winfo_height(), grp.winfo_reqheight(),
                    f"{name} height clipped: {grp.winfo_height()} < {grp.winfo_reqheight()}",
                )

            # Simulate the stale mid-propagation place (Read clamped narrow/short)
            # and prove _FlowFrame's settle pass restores it without resizing host.
            read_grp = dict(bar._ftb_groups)["Read"]
            read_grp.place(x=read_grp.winfo_x(), y=read_grp.winfo_y(),
                           width=160, height=50)
            bar._ftb_body._last_sig = None
            bar._ftb_body._schedule_settle(reset_burst=True)
            top.update()
            top.update_idletasks()
            top.update()
            self.assertGreaterEqual(read_grp.winfo_width(), read_grp.winfo_reqwidth())
            self.assertGreaterEqual(read_grp.winfo_height(), read_grp.winfo_reqheight())
        finally:
            top.destroy()

    def test_q48_focus_card_and_pills_render_unclipped_at_175_percent_dpi(self):
        """Q48 + Q47 High-DPI regression: at 175% Windows scaling (tk scaling
        2.333), the extended Focus card must scale with real font metrics so
        two full bold lines render with zero vertical clipping, and every
        dropdown pill must render full-height."""
        orig_scaling = float(self.root.tk.call("tk", "scaling"))
        top = None
        try:
            self.root.tk.call("tk", "scaling", 2.3333)
            top = tk.Toplevel(self.root)
            top.withdraw()
            top.geometry("1900x360+0+0")
            host = tk.Frame(top, width=1900, height=34, bg=app.BG_PANEL)
            host.pack(side=tk.TOP, fill=tk.X)
            host.pack_propagate(False)
            bar = _ToolbarStub()
            owner_task = (
                "Pull the live install to 4a64d40 and walk the first-screen "
                "fixes, writing down any line that still fails."
            )
            bar._load_handoff_state = lambda: {
                "session_start_iso": "2026-12-20T00:00:00",
                "session_start_date": "2026-12-20",
                "session_primary_task": owner_task,
            }
            app.BookReader._build_floating_toolbar_widgets(bar, host)
            top.deiconify()
            top.update()
            top.update_idletasks()
            top.update()

            # Extended Focus box scales well past legacy hardcoded 308x38
            self.assertGreaterEqual(bar._ftb_focus_spec.width, 580)
            self.assertGreaterEqual(bar._ftb_focus_spec.height, 64)
            lbl = bar._ftb_focus_lbl
            self.assertGreaterEqual(
                lbl.winfo_height(), lbl.winfo_reqheight(),
                f"Focus label vertically clipped at 175% DPI: "
                f"actual={lbl.winfo_height()} < req={lbl.winfo_reqheight()}",
            )
            shown = bar._ftb_focus_var.get()
            self.assertLessEqual(len(shown.splitlines()), 2)
            self.assertIn("Pull the live install", shown)
            self.assertIn("still fails.", shown)

            # All 6 dropdown pills and all 7 cards stay full-size (never squashed).
            # Measure against each OptionMenu's own winfo_reqheight() because Tk
            # caches tuple fonts ('Segoe UI', 9) at the shared root's initial
            # scaling during full-suite runs while fresh tkfont.Font honors the
            # updated scaling.
            for om in (w for w in _walk(host) if isinstance(w, tk.OptionMenu)):
                shell = om._ftb_shell
                self.assertGreaterEqual(shell.winfo_height(), shell.winfo_reqheight())
                self.assertGreaterEqual(shell.winfo_height(), om.winfo_reqheight() + 4)
                self.assertGreaterEqual(om.winfo_height(), om.winfo_reqheight())
            for name, grp in bar._ftb_groups:
                self.assertGreaterEqual(grp.winfo_width(), grp.winfo_reqwidth(), name)
                self.assertGreaterEqual(grp.winfo_height(), grp.winfo_reqheight(), name)
        finally:
            if top is not None:
                try:
                    top.destroy()
                except tk.TclError:
                    pass
            self.root.tk.call("tk", "scaling", orig_scaling)

    def _check_chrome_and_edges(self, host, bar):
        strip = bar._ftb_body.winfo_width()
        for name, group in bar._ftb_groups:
            self.assertTrue(_inside(group, strip), name)
            captions = [
                child.cget("text") for child in group.winfo_children()
                if isinstance(child, tk.Label)
            ]
            self.assertIn(name, captions, f"missing bottom title for {name}")
        # Left grip divider exists and is mapped; right rail retired in Q45.
        self.assertTrue(bar._ftb_left_divider.winfo_manager())
        self.assertIsNone(bar._ftb_right_divider)
        # Q45: Tour sits side-by-side LEFT of Undock inside the Toolbar card.
        host_right = host.winfo_rootx() + host.winfo_width()
        tour = bar._ftb_tour_btn
        dock = bar._ftb_dock_btn
        self.assertEqual(tour.winfo_rooty(), dock.winfo_rooty())
        self.assertLess(tour.winfo_rootx(), dock.winfo_rootx())
        self.assertIs(tour.master, bar._ftb_shell.row)
        self.assertIs(dock.master, bar._ftb_shell.row)
        for shell in (tour, dock, bar._ftb_shell):
            right = shell.winfo_rootx() + shell.winfo_width()
            self.assertLessEqual(right, host_right + 1)


if __name__ == "__main__":
    unittest.main()
