"""Headless tests for the first-screen words (lyceum.first_screen).

No GUI and no database.
"""
import unittest

from lyceum.first_screen import (chip_action, chip_text, measures_button,
                                 purpose_heading, purpose_placeholder,
                                 purpose_prompt, score_line)


class FirstScreenTest(unittest.TestCase):
    def test_purpose_asks_for_one_thing(self):
        self.assertEqual(purpose_heading(), "STATE YOUR PURPOSE")
        self.assertNotIn("GOAL", purpose_heading())
        self.assertNotIn("dated", purpose_prompt().lower())
        self.assertNotIn("goal", purpose_prompt().lower())
        self.assertIn("purpose", purpose_placeholder().lower())

    def test_score_is_a_finished_count(self):
        self.assertEqual(score_line(0, 3), "0 of 3 done")
        self.assertEqual(score_line(3, 3), "3 of 3 done")
        self.assertEqual(score_line(0, 0), "Add lead measures")
        for line in (score_line(0, 3), score_line(1, 3), score_line(3, 3)):
            self.assertNotIn("win", line.lower())

    def test_measures_button_names_the_window(self):
        self.assertEqual(measures_button(), "Daily lead measures")

    def test_chip_keeps_the_whole_sentence(self):
        sentence = ("Draft a mock packet — outline one synthetic hospice "
                    "packet and leave out one required document.")
        self.assertEqual(chip_text(sentence), sentence)
        self.assertNotIn("…", chip_text(sentence))

    def test_chip_action_names_mark_done(self):
        self.assertEqual(chip_action(False), "Mark done")
        self.assertEqual(chip_action(True), "Done today")
        self.assertNotIn("streak", chip_action(True).lower())
