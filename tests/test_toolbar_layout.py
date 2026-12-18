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
    ]


class TieredFlowLayoutTest(unittest.TestCase):
    def test_canonical_five_groups_and_tiers(self):
        names = [g.name for g in tl.TOOLBAR_GROUPS]
        self.assertEqual(names, ["Dictate", "Read", "Voice", "Text", "Actions"])
        self.assertEqual(tl.GROUP_TIER_BY_NAME["Dictate"], 0)
        self.assertEqual(tl.GROUP_TIER_BY_NAME["Read"], 0)
        self.assertEqual(tl.GROUP_TIER_BY_NAME["Voice"], 0)
        self.assertEqual(tl.GROUP_TIER_BY_NAME["Text"], 1)
        self.assertEqual(tl.GROUP_TIER_BY_NAME["Actions"], 1)

    def test_wide_1097_lands_on_two_schematic_rows(self):
        placed, total_h = tl.place_tiered_flow(_sample_items(), strip_width=940)
        self.assertEqual(
            tl.row_keys(placed),
            [["Dictate", "Read", "Voice"], ["Text", "Actions"]],
        )
        for p in placed:
            self.assertLessEqual(p.right, 940)
        self.assertGreater(total_h, 120)

    def test_narrow_760_wraps_whole_groups_into_three_schematic_rows(self):
        placed, total_h = tl.place_tiered_flow(_sample_items(), strip_width=600)
        self.assertEqual(
            tl.row_keys(placed),
            [["Dictate", "Read"], ["Voice"], ["Text", "Actions"]],
        )
        for p in placed:
            self.assertLessEqual(p.right, 600)
        self.assertGreater(total_h, 180)

    def test_very_narrow_wraps_every_group_without_splitting(self):
        placed, _ = tl.place_tiered_flow(_sample_items(), strip_width=340)
        self.assertEqual(
            tl.row_keys(placed),
            [["Dictate"], ["Read"], ["Voice"], ["Text"], ["Actions"]],
        )
        for p in placed:
            self.assertLessEqual(p.right, 340)

    def test_groups_on_same_row_equalize_height(self):
        placed, _ = tl.place_tiered_flow(_sample_items(), strip_width=940)
        by_key = {p.key: p for p in placed}
        # Row 0 max height is Read (64)
        self.assertEqual(by_key["Dictate"].height, 64)
        self.assertEqual(by_key["Read"].height, 64)
        self.assertEqual(by_key["Voice"].height, 64)
        # Row 1 max height is Actions (66)
        self.assertEqual(by_key["Text"].height, 66)
        self.assertEqual(by_key["Actions"].height, 66)

    def test_natural_tiered_size_is_compact_two_row_cockpit(self):
        w, h = tl.natural_tiered_size(_sample_items(), hpad=8, vpad=6)
        # Tier 0 = 8 + 215 + 8 + 300 + 8 + 310 + 8 = 857
        self.assertEqual(w, 857)
        # Height = 6 + 64 + 6 + 66 + 6 = 148
        self.assertEqual(h, 148)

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
