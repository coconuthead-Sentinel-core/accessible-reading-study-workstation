"""Headless tests for the Daily 10 Goals heading. No GUI."""
import unittest

from lyceum.ten_goals_view import (
    GOALS_INSTRUCTION, filled_line_count, goals_heading, reference_text,
)


class TenGoalsViewTest(unittest.TestCase):
    def test_one_line_is_not_a_finished_day(self):
        heading = goals_heading(1)
        self.assertEqual(heading, "1 line saved.")
        self.assertNotIn("streak", heading.lower())
        self.assertNotIn("done", heading.lower())

    def test_the_heading_never_says_streak(self):
        for n in (0, 2, 10):
            self.assertNotIn("streak", goals_heading(n).lower())
        self.assertNotIn("memory", GOALS_INSTRUCTION.lower())
        self.assertNotIn("already true", GOALS_INSTRUCTION.lower())

    def test_a_new_day_shows_the_last_saved_list(self):
        shown = reference_text("", "I keep the saved line")
        self.assertEqual(shown, "I keep the saved line")
        self.assertEqual(
            reference_text("I edited today", "I keep the saved line"),
            "I edited today")
        self.assertEqual(filled_line_count("I one\n\nI two\n"), 2)
