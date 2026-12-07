"""GATE-23 S1 + GATE-27 S2 — unmarked is not failed.

The headline test is `test_a_day_with_no_entry_is_not_red`. Measured against
the live table, 1,872 of 1,954 calendar cells rendered red (96%) because
"no row in habit_marks" was being drawn as "you failed". habit_marks records
completions and nothing else; a day with no row means nobody clicked.
"""

import unittest
from datetime import date

from lyceum import day_state as ds


CREATED = date(2026, 6, 15)
TODAY = date(2026, 12, 7)


class TestDayState(unittest.TestCase):
    def test_a_recorded_day_is_done(self):
        marks = {"2026-12-01": "done"}
        self.assertEqual(
            ds.day_state(date(2026, 12, 1), TODAY, CREATED, marks), ds.DONE)

    def test_a_day_with_no_entry_is_not_red(self):
        # THE defect. This is the whole point of the module.
        st = ds.day_state(date(2026, 12, 1), TODAY, CREATED, {})
        self.assertEqual(st, ds.UNRECORDED)
        self.assertNotIn(st, ds.RED_STATES)

    def test_only_an_explicit_miss_is_red(self):
        marks = {"2026-12-01": "missed"}
        st = ds.day_state(date(2026, 12, 1), TODAY, CREATED, marks)
        self.assertEqual(st, ds.MISSED)
        self.assertIn(st, ds.RED_STATES)

    def test_today_unmarked_is_pending_not_missed(self):
        self.assertEqual(ds.day_state(TODAY, TODAY, CREATED, {}), ds.PENDING)

    def test_the_future_is_not_tracked(self):
        self.assertEqual(
            ds.day_state(date(2026, 12, 25), TODAY, CREATED, {}), ds.NONE)

    def test_before_the_habit_existed_is_not_tracked(self):
        self.assertEqual(
            ds.day_state(date(2026, 1, 1), TODAY, CREATED, {}), ds.NONE)

    def test_after_retirement_is_not_tracked(self):
        # A habit abandoned in June must stop accruing anything at all.
        st = ds.day_state(date(2026, 11, 1), TODAY, CREATED, {},
                          retired_on="2026-06-30")
        self.assertEqual(st, ds.NONE)

    def test_days_inside_a_retired_habits_life_still_count(self):
        marks = {"2026-06-20": "done"}
        st = ds.day_state(date(2026, 6, 20), TODAY, CREATED, marks,
                          retired_on="2026-06-30")
        self.assertEqual(st, ds.DONE)

    def test_a_plain_set_of_dates_still_reads_as_done(self):
        # Backward compatibility: every row written before the status column
        # existed must keep meaning what it meant when it was written.
        self.assertEqual(
            ds.day_state(date(2026, 12, 1), TODAY, CREATED,
                         {"2026-12-01"}), ds.DONE)

    def test_accepts_iso_strings_as_well_as_dates(self):
        self.assertEqual(
            ds.day_state("2026-12-01", "2026-12-07", "2026-06-15",
                         {"2026-12-01": "done"}), ds.DONE)

    def test_unparseable_dates_do_not_raise(self):
        self.assertEqual(ds.day_state("not-a-date", TODAY, CREATED, {}),
                         ds.NONE)

    def test_a_missing_created_date_does_not_make_everything_none(self):
        # created_at is read from the database and can be absent.
        st = ds.day_state(date(2026, 12, 1), TODAY, None, {})
        self.assertEqual(st, ds.UNRECORDED)


class TestNextStatus(unittest.TestCase):
    def test_the_cycle_is_unrecorded_done_missed_unrecorded(self):
        self.assertEqual(ds.next_status(ds.UNRECORDED), ds.DONE)
        self.assertEqual(ds.next_status(ds.DONE), ds.MISSED)
        self.assertIsNone(ds.next_status(ds.MISSED))

    def test_pending_behaves_like_unrecorded(self):
        self.assertEqual(ds.next_status(ds.PENDING), ds.DONE)

    def test_red_requires_two_clicks_so_it_is_never_accidental(self):
        first = ds.next_status(ds.UNRECORDED)
        self.assertEqual(first, ds.DONE)
        self.assertEqual(ds.next_status(first), ds.MISSED)


class TestCounts(unittest.TestCase):
    def test_tallies_each_state_separately(self):
        t = ds.counts([ds.DONE, ds.DONE, ds.MISSED, ds.UNRECORDED, ds.NONE])
        self.assertEqual(t[ds.DONE], 2)
        self.assertEqual(t[ds.MISSED], 1)
        self.assertEqual(t[ds.UNRECORDED], 1)

    def test_an_unknown_state_raises_rather_than_landing_in_a_bucket(self):
        # Law 6: no catch-all bucket on a known enumeration.
        with self.assertRaises(ValueError):
            ds.counts([ds.DONE, "chartreuse"])


class TestCaptionAndRate(unittest.TestCase):
    def test_the_caption_names_unrecorded_days_as_not_a_miss(self):
        t = ds.counts([ds.DONE, ds.UNRECORDED, ds.UNRECORDED])
        cap = ds.honesty_caption(t)
        self.assertIn("no entry", cap)
        self.assertIn("not a miss", cap)

    def test_the_caption_omits_what_is_zero(self):
        t = ds.counts([ds.DONE, ds.DONE])
        self.assertNotIn("missed", ds.honesty_caption(t))

    def test_rate_counts_only_answered_days(self):
        # 2 done, 1 explicit miss, 100 days nobody touched -> 67%, not 2%.
        t = ds.counts([ds.DONE, ds.DONE, ds.MISSED] + [ds.UNRECORDED] * 100)
        self.assertAlmostEqual(ds.rate(t), 2 / 3.0, places=4)

    def test_rate_is_none_when_nothing_has_been_answered(self):
        # Law 5 again: no figure at all beats a figure that means nothing.
        t = ds.counts([ds.UNRECORDED] * 50)
        self.assertIsNone(ds.rate(t))


class TestMonthBounds(unittest.TestCase):
    def test_bounds_run_from_creation_to_today(self):
        lo, hi = ds.month_bounds(CREATED, TODAY)
        self.assertEqual(lo, (2026, 6))
        self.assertEqual(hi, (2026, 12))

    def test_a_retired_habit_stops_at_retirement(self):
        _, hi = ds.month_bounds(CREATED, TODAY, retired_on="2026-08-10")
        self.assertEqual(hi, (2026, 8))

    def test_clamp_refuses_to_page_before_the_habit_existed(self):
        self.assertEqual(ds.clamp_month(1970, 1, CREATED, TODAY), (2026, 6))

    def test_clamp_refuses_to_page_into_the_future(self):
        self.assertEqual(ds.clamp_month(2099, 12, CREATED, TODAY), (2026, 12))

    def test_clamp_leaves_a_month_in_range_alone(self):
        self.assertEqual(ds.clamp_month(2026, 9, CREATED, TODAY), (2026, 9))


if __name__ == "__main__":
    unittest.main()
