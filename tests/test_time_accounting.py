"""GATE-18 / Law 10 — a duration must be measured, never assumed."""
import unittest
from datetime import datetime, timedelta

from lyceum import time_accounting as ta

NOW = datetime(2026, 12, 7, 8, 55, 0)


class GapTest(unittest.TestCase):
    def test_the_owners_actual_case(self):
        """Away 03:53 -> 08:55. The log said 35m. It was 5h 2m."""
        prev = datetime(2026, 12, 7, 3, 53, 0).isoformat()
        self.assertEqual(ta.gap_minutes(prev, NOW), 302)
        self.assertEqual(ta.human_span(302), "5h 2m")

    def test_no_previous_entry_measures_nothing(self):
        self.assertIsNone(ta.gap_minutes(None, NOW))

    def test_unreadable_stamp_measures_nothing(self):
        self.assertIsNone(ta.gap_minutes("not a date", NOW))

    def test_future_stamp_measures_nothing(self):
        later = (NOW + timedelta(minutes=5)).isoformat()
        self.assertIsNone(ta.gap_minutes(later, NOW))


class ClassifyTest(unittest.TestCase):
    def test_normal_interval_is_measured_not_assumed(self):
        prev = (NOW - timedelta(minutes=16)).isoformat()
        c = ta.classify(prev, 15, NOW)
        self.assertEqual(c["basis"], "measured")
        self.assertEqual(c["minutes"], 16, "16 real minutes, not the 15 spinner")

    def test_long_gap_is_measured_in_full(self):
        prev = datetime(2026, 12, 7, 3, 53, 0).isoformat()
        c = ta.classify(prev, 15, NOW)
        self.assertEqual(c["minutes"], 302)
        self.assertTrue(c["outlier"])

    def test_first_entry_falls_back_to_the_interval_and_says_so(self):
        c = ta.classify(None, 15, NOW)
        self.assertEqual(c["basis"], "interval")
        self.assertEqual(c["minutes"], 15)
        self.assertIn("about", c["phrase"])

    def test_a_normal_gap_is_not_an_outlier(self):
        prev = (NOW - timedelta(minutes=15)).isoformat()
        self.assertFalse(ta.classify(prev, 15, NOW)["outlier"])

    def test_overnight_gap_is_an_outlier(self):
        prev = (NOW - timedelta(hours=18)).isoformat()
        self.assertTrue(ta.classify(prev, 60, NOW)["outlier"])


class PromptHonestyTest(unittest.TestCase):
    def test_prompt_states_the_real_window(self):
        """It asked '~15 min' when five hours had passed."""
        prev = datetime(2026, 12, 7, 3, 53, 0).isoformat()
        q = ta.window_question(prev, 15, NOW)
        self.assertIn("5h 2m", q)
        self.assertNotIn("15", q)

    def test_prompt_on_a_normal_gap_reads_naturally(self):
        prev = (NOW - timedelta(minutes=15)).isoformat()
        self.assertIn("15m", ta.window_question(prev, 15, NOW))

    def test_outlier_prompt_names_the_time_and_the_choice(self):
        prev = datetime(2026, 12, 7, 3, 53, 0).isoformat()
        p = ta.outlier_prompt(prev, 15, NOW)
        self.assertIn("03:53", p)
        self.assertIn("5h 2m", p)

    def test_no_outlier_prompt_when_the_gap_is_ordinary(self):
        prev = (NOW - timedelta(minutes=15)).isoformat()
        self.assertIsNone(ta.outlier_prompt(prev, 15, NOW))


class HumanSpanTest(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(ta.human_span(302), "5h 2m")
        self.assertEqual(ta.human_span(60), "1h")
        self.assertEqual(ta.human_span(47), "47m")
        self.assertEqual(ta.human_span(0), "0m")


class CoverageTest(unittest.TestCase):
    def test_unaccounted_time_is_named(self):
        logged, unaccounted = ta.coverage([60, 60], day_minutes=480)
        self.assertEqual(logged, 120)
        self.assertEqual(unaccounted, 360)

    def test_no_period_given_reports_only_what_is_logged(self):
        self.assertEqual(ta.coverage([30, 30]), (60, 0))

    def test_over_logging_does_not_go_negative(self):
        self.assertEqual(ta.coverage([600], day_minutes=480)[1], 0)


if __name__ == "__main__":
    unittest.main()
