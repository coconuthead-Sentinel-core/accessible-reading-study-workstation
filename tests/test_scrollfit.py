"""GATE-12: the scroll-region fitting kernel.

The tests that matter here are the ones named after the owner's own
report — the Career Gate he could not reach, and the scrollbar that was
already at the bottom of its travel.
"""
import unittest

from lyceum import scrollfit


class PinHeightTest(unittest.TestCase):

    def test_taller_content_is_left_at_its_natural_height(self):
        """THE defect. Pinning any number here freezes the frame and it
        can never grow to its children again."""
        self.assertEqual(scrollfit.pin_height(598, 955), scrollfit.NATURAL)

    def test_natural_is_zero_because_that_is_what_tk_reads_as_natural(self):
        """Not a style choice: Tk treats height=0 on a canvas window
        item as 'use the window's own requested size'. If this ever
        becomes None or -1 the frame stops growing."""
        self.assertEqual(scrollfit.NATURAL, 0)

    def test_a_taller_viewport_pins_the_viewport_so_expand_still_works(self):
        """The one case the original code got right, kept."""
        self.assertEqual(scrollfit.pin_height(900, 300), 900)

    def test_exactly_equal_is_natural_not_pinned(self):
        """Off-by-one here reintroduces the freeze at the exact moment
        the content finishes growing into the viewport."""
        self.assertEqual(scrollfit.pin_height(600, 600), scrollfit.NATURAL)

    def test_an_unmapped_widget_is_never_pinned_to_a_guess(self):
        """winfo_height() returns 1 before mapping. Pinning 1 px would
        collapse the dashboard to a hairline."""
        for view, content in ((1, 955), (0, 955), (-5, 955), (598, 0)):
            with self.subTest(view=view, content=content):
                self.assertEqual(scrollfit.pin_height(view, content),
                                 scrollfit.NATURAL)

    def test_garbage_is_natural_rather_than_an_exception(self):
        """This runs inside a <Configure> handler during teardown."""
        for bad in (None, "", "tall", object()):
            self.assertEqual(scrollfit.pin_height(bad, 100),
                             scrollfit.NATURAL)
            self.assertEqual(scrollfit.pin_height(100, bad),
                             scrollfit.NATURAL)


class MinimumHeightTest(unittest.TestCase):
    """The five Study panels wrote `height=max(720, event.height)`.

    That keeps a floor of 720 px -- and silently makes 720 a CEILING on
    the content too, because a pinned frame cannot grow. A panel needing
    900 px was pinned at 720 and the last 180 px were unreachable at any
    scroll position. The sweep of that room on 2026-12-02/03 did not
    catch it: nothing in those panels was scrolled past 720 px.
    """

    def test_the_floor_is_kept_when_both_view_and_content_are_short(self):
        self.assertEqual(scrollfit.pin_height(500, 300, min_height=720), 720)

    def test_the_floor_does_NOT_become_a_ceiling_on_the_content(self):
        """The defect. Old code returned 720 here and clipped 180 px."""
        self.assertEqual(scrollfit.pin_height(500, 900, min_height=720),
                         scrollfit.NATURAL)

    def test_a_viewport_taller_than_the_floor_still_fills(self):
        self.assertEqual(scrollfit.pin_height(1000, 300, min_height=720),
                         1000)

    def test_content_exactly_at_the_floor_is_left_free_to_grow(self):
        """At 720 the old code pinned, so the very next line of content
        added was unreachable. The boundary is where this bites."""
        self.assertEqual(scrollfit.pin_height(500, 720, min_height=720),
                         scrollfit.NATURAL)

    def test_omitting_the_floor_changes_nothing_for_existing_callers(self):
        for view in (1, 300, 598, 900):
            for content in (0, 300, 598, 955):
                with self.subTest(view=view, content=content):
                    self.assertEqual(
                        scrollfit.pin_height(view, content),
                        scrollfit.pin_height(view, content, min_height=0))

    def test_the_old_expression_is_reproduced_where_it_was_RIGHT(self):
        """max(720, event.height) was correct whenever the content was
        not the tallest. Those cases must not regress."""
        for view in (100, 500, 719, 720, 900, 1400):
            content = 200
            with self.subTest(view=view):
                self.assertEqual(
                    scrollfit.pin_height(view, content, min_height=720),
                    max(720, view))


class NeedsUpdateTest(unittest.TestCase):

    def test_an_unchanged_height_is_not_rewritten(self):
        """The caller re-enters on <Configure>; writing an unchanged
        value lets a resize trigger a resize."""
        self.assertFalse(scrollfit.needs_update(900, 900))

    def test_a_changed_height_is_written(self):
        self.assertTrue(scrollfit.needs_update(598, scrollfit.NATURAL))

    def test_tks_string_height_compares_equal_to_the_number(self):
        """itemcget returns a STRING. Comparing it to an int directly
        is always unequal, which rewrites the height on every event."""
        self.assertFalse(scrollfit.needs_update("900", 900))
        self.assertFalse(scrollfit.needs_update("900.0", 900))

    def test_an_empty_or_missing_current_reads_as_natural(self):
        self.assertFalse(scrollfit.needs_update(None, scrollfit.NATURAL))
        self.assertTrue(scrollfit.needs_update(None, 900))


class IsReachableTest(unittest.TestCase):
    """The owner's actual question: can I get to the Career Gate?"""

    def test_the_owners_exact_numbers_fail_before_the_fix(self):
        """Measured from his own screenshot's panel: 955 px of content
        inside a 598 px region. 'I already tried using the bar to slide
        it down to the bottom.'"""
        self.assertFalse(scrollfit.is_reachable(598, 955, 598))
        self.assertEqual(scrollfit.shortfall(955, 598), 357)

    def test_the_same_numbers_pass_once_the_region_follows_the_content(self):
        self.assertTrue(scrollfit.is_reachable(598, 955, 955))
        self.assertEqual(scrollfit.shortfall(955, 955), 0)

    def test_content_that_fits_needs_no_scrolling_at_all(self):
        self.assertTrue(scrollfit.is_reachable(600, 300, 600))

    def test_a_region_one_pixel_short_is_still_a_failure(self):
        """A gate that only catches gross clipping would have passed the
        half-visible Financial Gate row."""
        self.assertFalse(scrollfit.is_reachable(598, 955, 954))
        self.assertEqual(scrollfit.shortfall(955, 954), 1)


class TheContractTest(unittest.TestCase):
    """GATE-12 was the SECOND time this defect shipped (Money hub,
    2026-08-03). The law says a heuristic that misses twice becomes a
    contract, so the property is stated once, over the whole range."""

    def test_pinning_then_measuring_always_leaves_the_content_reachable(self):
        for view in (1, 100, 598, 600, 900, 1400):
            for content in (0, 73, 300, 598, 600, 955, 2000):
                pinned = scrollfit.pin_height(view, content)
                # The region a canvas reports is the greater of the
                # frame's actual height and its content's.
                region = max(pinned if pinned else content, content)
                with self.subTest(view=view, content=content):
                    self.assertTrue(
                        scrollfit.is_reachable(view, content, region),
                        f"{scrollfit.shortfall(content, region)} px "
                        f"unreachable at view={view} content={content}")


if __name__ == "__main__":
    unittest.main()
