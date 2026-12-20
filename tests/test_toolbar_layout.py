"""Headless unit tests for lyceum.toolbar_layout (zero Tkinter imports).

Verifies the five-group toolbar layout math against the 2026-12-16
accepted schematic:
  - 1097 px window (strip ~940 px): 2 rows -> [Dictate, Read, Voice] / [Text, Actions]
  - 760 px window (strip ~600 px): 3 rows -> [Dictate, Read] / [Voice] / [Text, Actions]
  - Row height equalization, natural floating size, bottom-border title notch,
    and WCAG 2.1 SC 1.4.3 contrast on every toolbar surface/text pair.
"""
from __future__ import annotations

import unittest

from lyceum import contrast
from lyceum import toolbar_layout as tl


def _sample_items():
    """Realistic pixel widths matching the rendered Windows toolbar groups."""
    return [
        tl.FlowItem("Dictate", width=215, height=62, tier=0),
        tl.FlowItem("Read", width=300, height=64, tier=0),
        tl.FlowItem("Voice", width=310, height=60, tier=0),
        tl.FlowItem("Text", width=235, height=62, tier=1),
        tl.FlowItem("Actions", width=165, height=66, tier=1),
        tl.FlowItem("Toolbar", width=192, height=62, tier=1),
        tl.FlowItem("Focus", width=330, height=62, tier=1),
    ]


class TieredFlowLayoutTest(unittest.TestCase):
    def test_canonical_seven_groups_and_tiers(self):
        names = [g.name for g in tl.TOOLBAR_GROUPS]
        self.assertEqual(
            names,
            ["Dictate", "Read", "Voice", "Text", "Actions", "Toolbar", "Focus"],
        )
        self.assertEqual(tl.GROUP_TIER_BY_NAME["Dictate"], 0)
        self.assertEqual(tl.GROUP_TIER_BY_NAME["Read"], 0)
        self.assertEqual(tl.GROUP_TIER_BY_NAME["Voice"], 0)
        self.assertEqual(tl.GROUP_TIER_BY_NAME["Text"], 1)
        self.assertEqual(tl.GROUP_TIER_BY_NAME["Actions"], 1)
        self.assertEqual(tl.GROUP_TIER_BY_NAME["Toolbar"], 1)
        self.assertEqual(tl.GROUP_TIER_BY_NAME["Focus"], 1)

    def test_wide_1097_lands_on_two_schematic_rows(self):
        # Without a right rail, a 1097 px window gives ~1050 px to the strip.
        placed, total_h = tl.place_tiered_flow(_sample_items(), strip_width=1050)
        self.assertEqual(
            tl.row_keys(placed),
            [["Dictate", "Read", "Voice"], ["Text", "Actions", "Toolbar", "Focus"]],
        )
        for p in placed:
            self.assertLessEqual(p.right, 1050)
        self.assertGreater(total_h, 120)

    def test_narrow_760_wraps_whole_groups_without_clipping(self):
        placed, total_h = tl.place_tiered_flow(_sample_items(), strip_width=720)
        self.assertEqual(
            tl.row_keys(placed),
            [["Dictate", "Read"], ["Voice"], ["Text", "Actions", "Toolbar"], ["Focus"]],
        )
        for p in placed:
            self.assertLessEqual(p.right, 720)
        self.assertGreater(total_h, 240)

    def test_very_narrow_wraps_every_group_without_splitting(self):
        placed, _ = tl.place_tiered_flow(_sample_items(), strip_width=350)
        self.assertEqual(
            tl.row_keys(placed),
            [["Dictate"], ["Read"], ["Voice"], ["Text"], ["Actions"], ["Toolbar"], ["Focus"]],
        )
        for p in placed:
            self.assertLessEqual(p.right, 350)

    def test_groups_on_same_row_equalize_height(self):
        placed, _ = tl.place_tiered_flow(_sample_items(), strip_width=1050)
        by_key = {p.key: p for p in placed}
        # Row 0 max height is Read (64)
        self.assertEqual(by_key["Dictate"].height, 64)
        self.assertEqual(by_key["Read"].height, 64)
        self.assertEqual(by_key["Voice"].height, 64)
        # Row 1 max height is Actions (66)
        self.assertEqual(by_key["Text"].height, 66)
        self.assertEqual(by_key["Actions"].height, 66)
        self.assertEqual(by_key["Toolbar"].height, 66)
        self.assertEqual(by_key["Focus"].height, 66)

    def test_natural_tiered_size_is_compact_two_row_cockpit(self):
        w, h = tl.natural_tiered_size(_sample_items(), hpad=8, vpad=6)
        # Tier 1 = 8 + 235 + 8 + 165 + 8 + 192 + 8 + 330 + 8 = 962
        self.assertEqual(w, 962)
        # Height = 6 + 64 + 6 + 66 + 6 = 148
        self.assertEqual(h, 148)

    def test_format_focus_banner_active_idle_and_truncation(self):
        idle = tl.format_focus_banner("Ignored while inactive", active=False)
        self.assertIn("No active sitting", idle)
        self.assertEqual(
            tl.format_focus_banner("  Walk   first-screen   fixes  ", active=True),
            "🎯 Walk first-screen fixes",
        )
        self.assertEqual(
            tl.format_focus_banner("", active=True),
            "🎯 Active sitting in progress",
        )
        long_task = "word " * 40
        out = tl.format_focus_banner(long_task, active=True, max_chars=50)
        self.assertLessEqual(len(out), 50)
        self.assertTrue(out.endswith("…"))

    def test_focus_box_geometry_scales_with_dpi_font_metrics(self):
        # 100% DPI (Segoe UI 10 bold: linespace=17, char_width=8)
        std = tl.focus_box_geometry(linespace=17, char_width=8)
        self.assertEqual(std.width, 344)
        self.assertEqual(std.height, 42)
        self.assertEqual(std.wraplength, 332)
        self.assertEqual(std.max_lines, 2)

        # 175% High-DPI (Segoe UI 10 bold: linespace=31, char_width=14)
        hidpi = tl.focus_box_geometry(linespace=31, char_width=14)
        self.assertEqual(hidpi.width, 602)
        self.assertEqual(hidpi.height, 70)
        self.assertEqual(hidpi.wraplength, 590)
        self.assertGreater(hidpi.height, 62)  # 2 full 31-px lines + breathing room

        # Defensive clamps on tiny/zero metrics
        clamped = tl.focus_box_geometry(linespace=0, char_width=1)
        self.assertGreaterEqual(clamped.width, 300)
        self.assertGreaterEqual(clamped.height, 32)
        self.assertGreaterEqual(clamped.wraplength, 120)

    def test_fit_focus_lines_bounds_lines_and_keeps_full_owner_sentence(self):
        # Realistic proportional 175%-DPI Segoe UI 10 bold average (~9.7 px/char)
        measure = lambda s: int(round(len(s) * 9.7))

        self.assertEqual(tl.fit_focus_lines("   ", 590, measure), "")
        self.assertEqual(
            tl.fit_focus_lines("🎯 Short focus", 590, measure),
            "🎯 Short focus",
        )

        # Real 108-char owner active sitting fits completely in 2 lines at 590 px
        sentence = (
            "🎯 Pull the live install to 4a64d40 and walk the first-screen "
            "fixes, writing down any line that still fails."
        )
        fitted = tl.fit_focus_lines(sentence, 590, measure, max_lines=2)
        lines = fitted.split("\n")
        self.assertEqual(len(lines), 2)
        self.assertFalse(fitted.endswith("…"))
        self.assertEqual(" ".join(lines), sentence)
        for ln in lines:
            self.assertLessEqual(measure(ln), 590)

        # Very long text truncates cleanly onto 2 lines ending with ellipsis
        huge = "🎯 " + " ".join(f"checkpoint{i}" for i in range(40))
        clipped = tl.fit_focus_lines(huge, 340, measure, max_lines=2)
        clipped_lines = clipped.split("\n")
        self.assertEqual(len(clipped_lines), 2)
        self.assertTrue(clipped_lines[-1].endswith("…"))
        for ln in clipped_lines:
            self.assertLessEqual(measure(ln), 340)

        # Single giant unbroken token never overflows max_width
        token = "X" * 80
        tok_out = tl.fit_focus_lines(token, 200, measure, max_lines=2)
        self.assertLessEqual(measure(tok_out), 200)
        self.assertTrue(tok_out.endswith("…"))

    def test_items_signature_detects_width_or_height_growth(self):
        stale = [
            tl.FlowItem("0", width=289, height=78, tier=0),
            tl.FlowItem("1", width=270, height=78, tier=0),
        ]
        grown_width = [
            tl.FlowItem("0", width=289, height=78, tier=0),
            tl.FlowItem("1", width=350, height=78, tier=0),
        ]
        grown_height = [
            tl.FlowItem("0", width=339, height=107, tier=0),
            tl.FlowItem("1", width=350, height=107, tier=0),
        ]
        sig_stale = tl.items_signature(1891, stale)
        self.assertEqual(sig_stale, tl.items_signature(1891, stale))
        self.assertNotEqual(sig_stale, tl.items_signature(1891, grown_width))
        self.assertNotEqual(sig_stale, tl.items_signature(1891, grown_height))
        self.assertNotEqual(sig_stale, tl.items_signature(1200, stale))

    def test_empty_items(self):
        placed, h = tl.place_tiered_flow([], strip_width=800, hpad=8, vpad=6)
        self.assertEqual(placed, [])
        self.assertEqual(h, 12)
        self.assertEqual(tl.natural_tiered_size([], hpad=8, vpad=6), (16, 12))


class BorderNotchGeometryTest(unittest.TestCase):
    def test_notch_is_centered_and_clears_corners(self):
        notch = tl.group_border_geometry(
            box_width=220, box_height=70, label_width=44, label_height=16,
            radius=8, label_pad=6,
        )
        self.assertEqual(notch.left, 1)
        self.assertEqual(notch.top, 1)
        self.assertEqual(notch.right, 218)
        self.assertEqual(notch.bottom, 61)
        self.assertEqual(notch.radius, 8)
        self.assertGreaterEqual(notch.gap_left, notch.left + notch.radius)
        self.assertLessEqual(notch.gap_right, notch.right - notch.radius)
        # Gap width equals label_width + 2 * label_pad = 56
        self.assertEqual(notch.gap_right - notch.gap_left, 56)
        # Centered around box_width / 2 = 110
        self.assertAlmostEqual((notch.gap_left + notch.gap_right) / 2.0, 110.0, delta=1.0)

    def test_tiny_box_clamps_gracefully_without_crashing(self):
        notch = tl.group_border_geometry(
            box_width=16, box_height=16, label_width=40, label_height=12,
        )
        self.assertLessEqual(notch.gap_left, notch.gap_right)
        self.assertGreater(notch.right, notch.left)
        self.assertGreater(notch.bottom, notch.top)


class ToolbarPaletteContrastTest(unittest.TestCase):
    """Every text surface introduced by the toolbar must clear WCAG 2.1 AA 4.5:1."""

    def test_toolbar_text_surfaces_clear_45_to_1(self):
        fg_text = "#f1f5f9"
        fg_muted = "#94a3b8"
        pairs = [
            ("picker value", tl.PICKER_BG, fg_text),
            ("picker hover", tl.PICKER_HOVER_BG, fg_text),
            ("dark pill", tl.PILL_DARK_BG, fg_text),
            ("dark pill hover", tl.PILL_DARK_HOVER, fg_text),
            ("active pill", tl.PILL_ACTIVE_BG, fg_text),
            ("group title / caption", tl.CHROME_BG, fg_muted),
            ("action label", tl.CHROME_BG, fg_text),
        ]
        for label, bg, fg in pairs:
            with self.subTest(label=label):
                ratio = contrast.ratio(bg, fg)
                self.assertGreaterEqual(
                    ratio, 4.5,
                    f"{label} ({fg} on {bg}) contrast {ratio:.2f}:1 < 4.5:1",
                )


if __name__ == "__main__":
    unittest.main()
