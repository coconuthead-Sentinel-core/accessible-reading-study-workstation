"""The microphone toolbar's five groups, measured in Tk.

2026-12-16. One Read frame was wider than a 760px strip, and
_FlowFrame does not wrap the first item on a row. Each job is one
flow item. At 1097 the first row is Dictate, Read, and Voice.
At 760 a whole group wraps, and nothing hangs past the strip.
"""
from __future__ import annotations

import unittest

import tkinter as tk

import sentinel_personal_development as app
from tests.gui_base import GuiTestCase, _shared_root


def _noop(*_a, **_k):
    return None


class _Bar:
    """Just enough of BookReader for the toolbar builder."""

    def __init__(self):
        self._ftb_is_docked = True
        self._whisper_quality_var = None
        self._ftb_read_scope_var = None
        self._ftb_read_color_var = None
        self.MIC_IDLE = "🎤  Voice note"
        self.MIC_RECORDING = "■  Stop mic"
        self.MIC_LABELS = (self.MIC_IDLE, self.MIC_RECORDING)
        self.HIGHLIGHT_COLORS = {
            "Yellow": "#fde047", "Teal": "#5eead4", "Indigo": "#a5b4fc"}
        self.available_voices = ["Windows: Microsoft David Desktop"]
        self.voice_var = tk.StringVar(
            master=_shared_root(), value=self.available_voices[0])
        self.READ_SPEEDS = {"🐢 Slower": (1.25, -2), "Normal": (1.0, 0)}
        self.read_speed_var = tk.StringVar(master=_shared_root(), value="Normal")
        self.study_preset_var = tk.StringVar(
            master=_shared_root(), value="ADHD focus")
        self._ftb_font_active = "dec"

    _floating_toolbar_drag_start = _noop
    _floating_toolbar_drag_motion = _noop
    _floating_toolbar_toggle = _noop
    _ftb_show_tour = _noop
    toggle_mic = _noop
    _set_mic_quality = _noop
    _ftb_read_toggle = _noop
    _on_voice_change = _noop
    _on_read_speed_change = _noop
    _study_font_step = _noop
    _on_study_preset_change = _noop
    _ftb_action_add = _noop
    _ftb_action_save = _noop
    _ftb_action_remove = _noop
    _ftb_grow_host = app.BookReader._ftb_grow_host
    _ftb_set_font_toggle = app.BookReader._ftb_set_font_toggle
    _ftb_labeled_picker = app.BookReader._ftb_labeled_picker


def _rows(groups):
    lines = {}
    for name, widget in groups:
        lines.setdefault(widget.winfo_y(), []).append(name)
    return [lines[y] for y in sorted(lines)]


def _inside(widget, limit):
    return widget.winfo_x() + widget.winfo_width() <= limit + 1


class ToolbarGroupMeasureTest(GuiTestCase):
    def _build(self, width):
        top = tk.Toplevel(self.root)
        top.withdraw()
        top.geometry(f"{width}x280")
        host = tk.Frame(top, width=width, height=280, bg="#0f172a")
        host.pack(fill=tk.BOTH, expand=True)
        bar = _Bar()
        app.BookReader._build_floating_toolbar_widgets(bar, host)
        top.deiconify()
        top.geometry(f"{width}x280+0+0")
        top.update()
        bar._ftb_body._reflow()
        top.update_idletasks()
        return top, host, bar

    def test_wide_window_is_two_rows(self):
        top, host, bar = self._build(1097)
        try:
            self.assertGreater(bar._ftb_body.winfo_width(), 1)
            self.assertEqual(
                _rows(bar._ftb_groups),
                [["Dictate", "Read", "Voice"], ["Text", "Actions"]])
            self._edges_inside(host, bar)
        finally:
            top.destroy()

    def test_narrow_window_wraps_whole_groups(self):
        top, host, bar = self._build(760)
        try:
            self.assertGreater(bar._ftb_body.winfo_width(), 1)
            self.assertEqual(
                _rows(bar._ftb_groups),
                [["Dictate", "Read"], ["Voice"], ["Text", "Actions"]])
            strip = bar._ftb_body.winfo_width()
            for _name, group in bar._ftb_groups:
                self.assertLessEqual(group.winfo_reqwidth(), strip)
            self._edges_inside(host, bar)
        finally:
            top.destroy()

    def test_grow_host_keeps_the_wrapped_rows(self):
        top, host, bar = self._build(760)
        try:
            body_h = bar._ftb_body.winfo_height()
            host.configure(height=34)
            app.BookReader._ftb_grow_host(bar, host, body_h)
            self.assertGreaterEqual(int(host.cget("height")), body_h)
            self._edges_inside(host, bar)
        finally:
            top.destroy()

    def _edges_inside(self, host, bar):
        strip = bar._ftb_body.winfo_width()
        for _name, group in bar._ftb_groups:
            self.assertTrue(_inside(group, strip), _name)
        window = host.winfo_width()
        for shell in (bar._ftb_dock_btn, ):
            self.assertTrue(_inside(shell, window))
        for child in host.winfo_children():
            if isinstance(child, tk.Button) and "Tour" in child.cget("text"):
                self.assertTrue(_inside(child, window))


if __name__ == "__main__":
    unittest.main()
