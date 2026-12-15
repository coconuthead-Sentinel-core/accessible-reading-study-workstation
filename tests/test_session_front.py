"""Headless tests for Begin Session and the matrix counts. No GUI."""
import unittest

from lyceum.session_front import (
    PLANNING_NEXT, do_now_count_label, front_do_now, leftover_line,
    matrix_ticker, opening_task, treasury_is_peer,
)


class SessionFrontTest(unittest.TestCase):
    def test_the_saved_task_is_first_and_not_copied(self):
        body = ("[ ] Continue filling out the remaining work\n"
                "[ ] Continue filling out the remaining work\n"
                "• older dashboard line\n")
        out = front_do_now(body, "Show the march count")
        self.assertTrue(out.startswith("[ ] Show the march count"))
        self.assertEqual(out.count("Show the march count"), 1)
        self.assertEqual(out.count("remaining work"), 1)
        self.assertIn("older dashboard line", out)
        self.assertLess(out.index("Show the march count"),
                        out.index("remaining work"))

    def test_notes_are_not_a_part_of_this_box(self):
        notes = "session notes that belong in the other box"
        out = front_do_now("[ ] older\n", "the one focus")
        self.assertNotIn(notes, out)
        self.assertNotIn("session notes", out)

    def test_an_empty_task_leaves_the_box_unchanged(self):
        body = "[ ] already there\n"
        self.assertEqual(front_do_now(body, "  "), body.rstrip("\n"))

    def test_each_matrix_number_says_what_it_counts(self):
        line = matrix_ticker(0, 0, 26, False)
        self.assertIn("Finished this block: 0", line)
        self.assertIn("Finished today: 0", line)
        self.assertIn("Most finished in one day: 26", line)
        self.assertIn("Not running", line)
        self.assertIn("Planning is next", PLANNING_NEXT)
        self.assertIn("Ideas", PLANNING_NEXT)
        self.assertEqual(opening_task("Show the march count"),
                         "Show the march count")
        self.assertEqual(opening_task("  "), "Name one task for this sitting.")
        self.assertIn("not today's task", leftover_line(0, 16))
        self.assertEqual(leftover_line(0, 0), "")
        self.assertEqual(do_now_count_label(16), "16 lines")
        self.assertEqual(do_now_count_label(1), "1 line")
        self.assertFalse(treasury_is_peer(False))
        self.assertTrue(treasury_is_peer(True))
