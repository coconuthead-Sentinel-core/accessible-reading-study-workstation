"""Headless tests for Plan tomorrow (lyceum.plan_tomorrow). No GUI."""
import unittest
from datetime import date

from lyceum.plan_tomorrow import advance_schedule_day, empty_day_sentence


class PlanTomorrowTest(unittest.TestCase):
    def test_the_box_moves_one_day(self):
        new_iso, message = advance_schedule_day("2026-12-14", date(2026, 12, 14))
        self.assertEqual(new_iso, "2026-12-15")
        self.assertIn("December 15, 2026", message)
        self.assertNotIn("December 16", message)

    def test_a_stale_box_is_named_before_it_moves_one_day(self):
        new_iso, message = advance_schedule_day("2026-12-14", date(2026, 12, 15))
        self.assertEqual(new_iso, "2026-12-15")
        self.assertIn("December 14, 2026", message)
        self.assertIn("Today is", message)
        self.assertIn("December 15, 2026", message)
        self.assertNotIn("December 16", message)

    def test_an_empty_target_day_is_called_empty(self):
        self.assertIn("no tasks filed", empty_day_sentence(0))
        self.assertEqual(empty_day_sentence(2), "")
