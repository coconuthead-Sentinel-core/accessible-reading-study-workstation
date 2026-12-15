"""Headless tests for the Treasury next door. No GUI."""
import unittest

from lyceum.treasury_board import (
    DOORS, WHY_CAPTION, board_line, next_door, set_aside_figure,
)


class TreasuryBoardTest(unittest.TestCase):
    def test_the_first_door_is_next_when_none_are_opened(self):
        door = next_door(set())
        self.assertEqual(door.key, "money_hub")
        line = board_line(set())
        self.assertIn("Next: Money Hub", line)
        self.assertIn("Opens", line)
        self.assertNotIn("Already opened", line)

    def test_an_opened_door_is_named_and_the_next_one_moves_on(self):
        used = {"money_hub"}
        self.assertEqual(next_door(used).key, "pay_first")
        line = board_line(used)
        self.assertIn("Next: Pay First", line)
        self.assertIn("Already opened: Money Hub", line)

    def test_audit_is_not_the_first_door(self):
        self.assertNotEqual(next_door(set()).key, "audit")
        self.assertEqual(len(DOORS), 17)

    def test_the_board_shows_the_stored_set_aside(self):
        self.assertEqual(set_aside_figure(0), "Set aside: $0.00.")
        self.assertEqual(set_aside_figure(16), "Set aside: $16.00.")
        self.assertEqual(set_aside_figure(12.5), "Set aside: $12.50.")

    def test_the_why_line_is_the_words_your_why(self):
        self.assertEqual(WHY_CAPTION, "your Why")
        self.assertNotIn("vour", WHY_CAPTION.lower())
