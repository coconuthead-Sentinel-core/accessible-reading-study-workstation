"""GATE-14 / Law 10 — the Wheel trend must plot dates, not button presses."""
import unittest
from datetime import date

from lyceum import wheel_trend as wt


class SpokeAverageTest(unittest.TestCase):
    def test_plain_average(self):
        self.assertEqual(wt.spoke_average([2, 4, 6]), 4.0)

    def test_unrated_spoke_is_skipped_not_zeroed(self):
        """The 8th spoke is NULL on every pre-existing snapshot."""
        self.assertEqual(wt.spoke_average([4, 4, None]), 4.0)

    def test_all_unrated_is_none(self):
        self.assertIsNone(wt.spoke_average([None, None]))

    def test_a_null_spoke_does_not_drag_the_average_down(self):
        with_null = wt.spoke_average([8, 8, 8, None])
        self.assertEqual(with_null, 8.0, "an unasked question is not a zero")


class DailySeriesTest(unittest.TestCase):
    def test_one_point_per_date(self):
        rows = [("2026-08-06", 8, 6), ("2026-08-06", 8, 6),
                ("2026-08-12", 7, 5)]
        self.assertEqual(len(wt.daily_series(rows)), 2)

    def test_last_save_of_a_day_wins(self):
        """2026-08-08 had three real re-scores; the final one is the answer."""
        rows = [("2026-08-08", 2, 2), ("2026-08-08", 5, 5),
                ("2026-08-08", 9, 9)]
        self.assertEqual(wt.daily_series(rows), [(date(2026, 8, 8), 9.0)])

    def test_sorted_oldest_first_regardless_of_input_order(self):
        rows = [("2026-09-01", 5), ("2026-08-01", 3)]
        self.assertEqual([d for d, _ in wt.daily_series(rows)],
                         [date(2026, 8, 1), date(2026, 9, 1)])

    def test_unparseable_dates_are_dropped_not_crashed_on(self):
        self.assertEqual(wt.daily_series([("banana", 5)]), [])

    def test_rows_with_no_ratings_are_dropped(self):
        self.assertEqual(wt.daily_series([("2026-08-01", None, None)]), [])


class SpacingTest(unittest.TestCase):
    def test_gaps_are_proportional_to_elapsed_days(self):
        """1 Jan, 2 Jan, 31 Jan: the long gap must LOOK long."""
        days = [date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 31)]
        xs = wt.x_positions(days, 0, 300)
        self.assertAlmostEqual(xs[0], 0.0)
        self.assertAlmostEqual(xs[2], 300.0)
        self.assertLess(xs[1], 20, "day 2 of 30 must sit near the left edge")

    def test_index_spacing_would_have_put_the_middle_point_at_half(self):
        """The defect, stated as a test: index spacing gives 150."""
        days = [date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 31)]
        self.assertNotAlmostEqual(wt.x_positions(days, 0, 300)[1], 150.0)

    def test_single_point_does_not_divide_by_zero(self):
        self.assertEqual(wt.x_positions([date(2026, 1, 1)], 0, 300), [0.0])

    def test_all_same_day_collapses_left_without_error(self):
        days = [date(2026, 1, 1)] * 3
        self.assertEqual(wt.x_positions(days, 10, 300), [10.0, 10.0, 10.0])

    def test_empty(self):
        self.assertEqual(wt.x_positions([], 0, 300), [])


class CaptionTest(unittest.TestCase):
    def test_says_when_days_were_merged(self):
        rows = [("2026-08-06", 5), ("2026-08-06", 6), ("2026-08-20", 7)]
        self.assertIn("more than one save", wt.caption(rows))

    def test_quiet_when_there_is_nothing_to_explain(self):
        rows = [("2026-08-06", 5), ("2026-08-20", 7)]
        self.assertNotIn("more than one save", wt.caption(rows))

    def test_empty_is_a_sentence_not_a_blank(self):
        self.assertIn("No snapshots", wt.caption([]))


if __name__ == "__main__":
    unittest.main()
