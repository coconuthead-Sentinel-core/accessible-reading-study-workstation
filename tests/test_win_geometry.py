"""GATE-19 R5 / GATE-21 L3 / GATE-23 S4 — window geometry as one contract.

Four rooms shipped the same defect. These tests pin the two non-obvious
rules: a saved position is clamped to the screen actually in use, and a
maximized geometry is never remembered.
"""

import unittest

from lyceum import win_geometry as wg


class TestParse(unittest.TestCase):
    def test_parses_a_normal_geometry(self):
        self.assertEqual(wg.parse("620x500+40+180"),
                         wg.Geometry(620, 500, 40, 180))

    def test_parses_negative_offsets(self):
        # A window on a monitor left of the primary reports a negative x.
        self.assertEqual(wg.parse("620x500+-1920+10"),
                         wg.Geometry(620, 500, -1920, 10))

    def test_rejects_junk(self):
        for bad in (None, "", "   ", "wide x tall", "620x500", 620,
                    "620x500+40", "620x500+40+180+9"):
            self.assertIsNone(wg.parse(bad), repr(bad))

    def test_rejects_the_unmapped_placeholder(self):
        # Tk reports 1x1+0+0 before a window has been mapped. Persisting it
        # would open the room as a one-pixel dot on the next launch.
        self.assertIsNone(wg.parse("1x1+0+0"))

    def test_round_trips(self):
        self.assertEqual(wg.parse("800x600+10+20").to_str(), "800x600+10+20")


class TestClamp(unittest.TestCase):
    def test_a_position_saved_on_a_second_monitor_is_pulled_back(self):
        # THE defect this guards: a geometry saved while a second screen was
        # attached strands the window off-screen when that screen is gone,
        # with no way to drag it back.
        g = wg.Geometry(620, 500, -1920, 40)
        out = wg.clamp(g, 1920, 1080, 540, 430)
        self.assertEqual(out.x, 0)
        self.assertEqual(out.y, 40)

    def test_clamps_a_window_wider_than_the_screen(self):
        out = wg.clamp(wg.Geometry(3000, 2000, 0, 0), 1280, 800, 540, 430)
        self.assertEqual((out.w, out.h), (1280, 800))

    def test_never_shrinks_below_the_content_floor(self):
        out = wg.clamp(wg.Geometry(100, 100, 0, 0), 1920, 1080, 540, 430)
        self.assertEqual((out.w, out.h), (540, 430))

    def test_keeps_the_window_fully_on_screen(self):
        out = wg.clamp(wg.Geometry(620, 500, 1900, 1070), 1920, 1080, 540, 430)
        self.assertLessEqual(out.x + out.w, 1920)
        self.assertLessEqual(out.y + out.h, 1080)

    def test_a_tiny_screen_does_not_produce_a_negative_position(self):
        out = wg.clamp(wg.Geometry(620, 500, 300, 300), 400, 300, 540, 430)
        self.assertGreaterEqual(out.x, 0)
        self.assertGreaterEqual(out.y, 0)


class TestShouldRemember(unittest.TestCase):
    def test_remembers_an_ordinary_geometry(self):
        self.assertEqual(wg.should_remember("620x500+40+180", 1920, 1080),
                         "620x500+40+180")

    def test_refuses_when_the_window_manager_says_zoomed(self):
        self.assertIsNone(
            wg.should_remember("620x500+40+180", 1920, 1080, zoomed=True))

    def test_refuses_a_near_fullscreen_geometry(self):
        # A window DRAGGED to fill the screen is the same act as pressing
        # maximize, and state() does not report it. These rooms are sized
        # deliberately small; persisting a full-screen size silently undoes
        # the fix on the next open.
        self.assertIsNone(wg.should_remember("1900x1040+0+0", 1920, 1080))

    def test_the_margin_boundary_is_not_off_by_one(self):
        # width 1920-60 = 1860 counts as fullscreen; 1859 does not.
        self.assertIsNone(wg.should_remember("1860x500+0+0", 1920, 1080))
        self.assertIsNotNone(wg.should_remember("1859x500+0+0", 1920, 1080))

    def test_refuses_junk_rather_than_storing_it(self):
        self.assertIsNone(wg.should_remember("not a geometry", 1920, 1080))
        self.assertIsNone(wg.should_remember(None, 1920, 1080))


class TestPlace(unittest.TestCase):
    def test_a_saved_geometry_wins(self):
        g = wg.place("700x560+120+90", 1920, 1080, 620, 500, 540, 430)
        self.assertEqual(g.to_str(), "700x560+120+90")

    def test_falls_back_to_centre_when_nothing_is_saved(self):
        g = wg.place(None, 1920, 1080, 620, 500, 540, 430)
        self.assertEqual(g.w, 620)
        self.assertEqual(g.h, 500)
        self.assertAlmostEqual(g.x, (1920 - 620) // 2, delta=2)

    def test_lower_left_keeps_the_room_off_what_you_are_reading(self):
        g = wg.place(None, 1920, 1080, 620, 500, 540, 430,
                     corner="lower-left")
        centred = wg.place(None, 1920, 1080, 620, 500, 540, 430)
        self.assertEqual(g.x, 40)
        # Lower AND further left than centred, with the bottom edge near the
        # bottom of the screen -- so the ⏱ popup's top-right corner and
        # whatever is being read in the middle both stay clear.
        self.assertGreater(g.y, centred.y)
        self.assertLess(g.x, centred.x)
        self.assertGreaterEqual(g.y + g.h, 1080 - 160)

    def test_a_fullscreen_saved_geometry_is_refused_on_read_too(self):
        # The owner's stored time_log_geometry was "1894x860+1+71", written
        # by the code that had no guard. should_remember() stops NEW ones;
        # without this, the old value would reopen the room full-screen for
        # ever and the fix would look like it worked.
        g = wg.place("1894x860+1+71", 1920, 1080, 620, 500, 540, 430,
                     corner="lower-left")
        self.assertEqual((g.w, g.h), (620, 500))
        self.assertEqual(g.x, 40)

    def test_a_saved_geometry_that_merely_fills_a_small_screen_is_refused(self):
        g = wg.place("1000x740+0+0", 1024, 768, 620, 500, 540, 430)
        self.assertEqual((g.w, g.h), (620, 500))

    def test_a_saved_offscreen_position_is_clamped_not_honoured(self):
        g = wg.place("620x500+-3000+0", 1920, 1080, 620, 500, 540, 430)
        self.assertEqual(g.x, 0)

    def test_default_size_is_fitted_to_a_small_screen(self):
        g = wg.place(None, 800, 600, 880, 680, 640, 470)
        self.assertLessEqual(g.w, 800)
        self.assertLessEqual(g.h, 600)
        self.assertGreaterEqual(g.w, 640)

    def test_the_result_is_always_on_screen(self):
        for sw, sh in ((1920, 1080), (1366, 768), (1024, 768), (800, 600)):
            g = wg.place(None, sw, sh, 880, 680, 640, 470)
            self.assertGreaterEqual(g.x, 0)
            self.assertGreaterEqual(g.y, 0)


if __name__ == "__main__":
    unittest.main()
