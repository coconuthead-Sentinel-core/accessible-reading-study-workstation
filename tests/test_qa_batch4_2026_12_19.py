"""Unit + real-Tk regression tests for Batch 4 (Q34 URL speech + Q35 Speed pill + Fix Log skill).

Uses tests.gui_base.GuiTestCase / _shared_root() (AGENTS.md #12) and measures
real rendered pixel widths (AGENTS.md #11) to guarantee Speed labels ('🐇 Faster',
'🐢 Slower', '🐢 Slowest') never clip under the dropdown chevron while preserving
the 2-row floating toolbar layout at 1097 px.
"""
from __future__ import annotations

import os
import tkinter as tk
import tkinter.font as tkfont
import unittest

import sentinel_personal_development as app
from lyceum import labels as _labels
from lyceum.reading import piper_utterances
from lyceum.text_norm import normalize_for_speech
from tests.gui_base import GuiTestCase, _shared_root
from tests.test_toolbar_groups import _ToolbarStub, _rows, _walk

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Batch4KernelAndSkillTest(unittest.TestCase):
    def test_q35_display_width_counts_wide_emojis_as_two_cells(self):
        self.assertEqual(_labels.display_width("Normal"), 6)
        self.assertEqual(_labels.display_width("🐇 Faster"), 9)
        self.assertEqual(_labels.display_width("🐢 Slower"), 9)
        self.assertEqual(_labels.display_width("🐢 Slowest"), 10)
        self.assertEqual(
            _labels.widest_display(("Normal", "🐇 Faster", "🐢 Slower", "🐢 Slowest")),
            10,
        )

    def test_q34_ryan_reproducer_sentence_has_no_raw_url_or_uuid(self):
        repro = (
            "The turtle and rabbit icons take extra width, pushing the final "
            "letter under the dropdown arrow. I logged **`Q35`** in "
            "[qa_walk_2026-12-18.md](file:///C:/Users/example/.gemini/antigravity/"
            "brain/718c1302-a824-412c-9b12-6ac5af2ad811/qa_walk_2026-12-18.md) "
            "alongside `Q34` (shortening raw URLs when read aloud) so we widen "
            "that Speed box cleanly in the next batch."
        )
        cleaned = normalize_for_speech(repro)
        utts = piper_utterances(cleaned)
        self.assertGreaterEqual(len(utts), 2)
        for u in utts:
            self.assertNotIn("file://", u)
            self.assertNotIn("718c1302", u)
            self.assertNotIn("*", u)
            self.assertLessEqual(len(u), 220)

    def test_sentinel_fix_log_skill_and_running_log_exist(self):
        skill = os.path.join(_REPO, ".claude", "skills", "sentinel-fix-log", "SKILL.md")
        fix_log = os.path.join(_REPO, "docs", "wiki", "Sentinel-Fix-Log.md")
        self.assertTrue(os.path.isfile(skill), "sentinel-fix-log SKILL.md missing")
        self.assertTrue(os.path.isfile(fix_log), "Sentinel-Fix-Log.md missing")
        with open(skill, encoding="utf-8") as f:
            stext = f.read()
        self.assertIn("pseudocode", stext.lower())
        self.assertIn("Sentinel-Fix-Log.md", stext)
        with open(fix_log, encoding="utf-8") as f:
            ltext = f.read()
        for marker in ("Q24", "Q32", "Q34", "Q35", "**Pseudocode:**"):
            self.assertIn(marker, ltext)


class Batch4SpeedPillRealTkTest(GuiTestCase):
    def test_q35_speed_optionmenu_fits_every_speed_label_and_keeps_two_rows(self):
        top = tk.Toplevel(self.root)
        top.withdraw()
        top.geometry("1097x320")
        host = tk.Frame(top, width=1097, height=320, bg=app.BG_PANEL)
        host.pack(fill=tk.BOTH, expand=True)
        bar = _ToolbarStub()
        # Include all 4 production speed options (including widest '🐢 Slowest').
        bar.READ_SPEEDS = {
            "🐢 Slowest": (1.55, -5),
            "🐢 Slower":  (1.25, -2),
            "Normal":     (1.0, 0),
            "🐇 Faster":  (0.85, 2),
        }
        bar.read_speed_var = tk.StringVar(master=_shared_root(), value="🐢 Slowest")
        app.BookReader._build_floating_toolbar_widgets(bar, host)
        top.deiconify()
        top.geometry("1097x320+0+0")
        top.update()
        bar._ftb_body._reflow()
        top.update_idletasks()
        top.update()
        try:
            # 1. Two-row schematic at 1097 px still holds!
            self.assertEqual(
                _rows(bar._ftb_groups),
                [["Dictate", "Read", "Voice"], ["Text", "Actions", "Toolbar", "Focus"]],
            )
            # 2. Measure real Speed OptionMenu width vs every speed label's pixel width.
            menus = [w for w in _walk(host) if isinstance(w, tk.OptionMenu)]
            speed_menu = next(
                m for m in menus if str(m.cget("text")) == "🐢 Slowest"
            )
            font = tkfont.Font(root=self.root, family="Segoe UI", size=9)
            actual_w = speed_menu.winfo_width()
            for lbl in bar.READ_SPEEDS.keys():
                bar.read_speed_var.set(lbl)
                top.update_idletasks()
                text_px = font.measure(lbl)
                self.assertGreaterEqual(
                    actual_w, text_px + 6,
                    f"Speed OptionMenu clips {lbl!r} (widget={actual_w}px, text={text_px}px)",
                )
        finally:
            top.destroy()


if __name__ == "__main__":
    unittest.main()
